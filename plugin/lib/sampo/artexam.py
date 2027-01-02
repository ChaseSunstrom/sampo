"""A local model on art and interface design, beside pages that Claude made for the same briefs (T-15254).

The model works in the sandbox of sampo sealed on an empty folder, with one tool more: it can look at its page as a browser
draws it, on any screen size and at any moment of a motion. The result is one file without anything from outside. What can be
measured is measured on both (errors, text that is cut off, overlaps or is hard to read, a page wider than the screen) and
listed as a hint: a page's own script could falsify it. The verdict is a blind one, from pictures whose names don't say who
made them.

  sampo exam art run --model PROFILE [ID...]   one page for each brief
  sampo exam art sheet --model PROFILE         pictures of both, as pairs a and b in an order only key.json tells
  … sheet --model PROFILE --from FOLDER        beside another maker's pages (FOLDER/ID/index.html), pictures and key in with-FOLDER
"""
import base64
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import tempfile
import time

from sampo import core as c, sealed

SECONDS = 10800
METHOD = "-3"  # raised when the way of working changes: each way keeps its own pages
UI = "plugin/skills/playbooks/references/ui/"
BRIEFS = {  # id: (the page Claude made, the brief)
    "studio": (UI + "examples/composition.html",
               "The home page of Kilnroom, a small pottery studio three streets from the station, open to people who come after work. Its idea is that a "
               "visitor sees this week's wheels and kiln live: who booked which wheel on which evening, how the shelf for Thursday's firing (cone 6, "
               "1222 °C) fills with bowls, mugs, vases and jugs, each with its maker's name, and what is still free. One main action: book Thursday, "
               "18:00. Also what an evening is like, and prices. Some names are long (María Guadalupe Ximénez-Ó Súilleabháin de la Cruz)."),
    "rides": (UI + "examples/data-viz.html",
              "A page for the city council about Pedal Quay, a bike share. Its one message: weekday rides rose 47% on last year once the Mill Bridge "
              "opened. Rides per weekday 2025, January to December: 410 430 520 610 690 760 790 780 700 610 480 420. 2026, January to October: 450 470 "
              "640 880 1010 1120 1160 1150 1090 960. The bridge opened in March 2026. Show it so that someone who has ten seconds gets it right and "
              "someone who has five minutes can check every number."),
    "crate": (UI + "examples/game-feel.html",
              "A tiny browser game with one verb: smash a wooden crate. Eight strikes break it and it drops coins. Every hit has to feel good "
              "(weight, shake, splinters, sound that is off until asked for), by mouse, touch and keyboard. A player can turn the shake down and "
              "flashing off, and someone who asks the system for less motion gets a calm version that still feels like a hit. After it breaks, a new one comes."),
    "matter": (UI + "templates/scene.html",
               "A full-screen 3D scene in raw WebGL2 with no library: one soft, slowly breathing object of a material people want to touch, lit like a "
               "product photograph, on a dark ground. It turns with the pointer and by arrow keys. It must stay smooth on a laptop, show a still "
               "picture when WebGL is missing, and hold still for someone who asks for less motion."),
    "dots": (UI + "templates/effect-particle-words.html",
             "A hero effect: thousands of small dots drift, then gather into one word at a time: MOTION, FORM, LIGHT. The pointer pushes the dots away "
             "and they settle back; a click or Enter shows the next word. The words have to be readable when formed. It must hold still, with a word "
             "formed, for someone who asks for less motion, and rest when it is off the screen."),
    "generations": ("docs/assets/diagrams/kalevala-dark.svg",
                    "A diagram, as one HTML page that holds one SVG, of how a program improves itself. Twenty-six aspects (initiative, efficiency, "
                    "self-repair and 23 more) each climb on their own from a sealed first generation. Shared input for all: ideas worth building, and "
                    "lessons ever learned. One generation: seed (at most 8 missions, ranked by value), build (each mission a task), critique (an exam "
                    "on seeded repositories in six languages), select (kept only if it beats its parent), and back to the next generation; a rejected "
                    "one returns its lessons. A developer has to be able to follow it in half a minute. Dark ground."),
}
SYSTEM = """You are a designer and front-end engineer with high standards. You make one page from a brief, in the empty folder {root}, as the single file
index.html: all styles, scripts and drawings inside it, nothing loaded from anywhere, no library. The sandbox has no network. Use the tools.
How to work:
1. Read what you need of the craft notes in guide/ first (cat guide/NAME): {guides}. Two or three that fit this brief, not all.
2. Write down three directions that differ in composition and not only in colour, each in two sentences: who looks at this and what they must feel
   or know after five seconds; the one picture that only this subject could have. The first idea most people would have is the wrong one: a
   centred headline over a gradient, three equal cards, glowing blobs, emoji as icons, purple on black, cream with a serif and one rust accent,
   near-black with one amber accent, a dashboard of panels, small spaced monospace labels, invented numbers and codes. Take the boldest one that
   still says the brief's message, with colours, type and materials from the subject's own world.
3. Write the page. The subject is the page, large, and not a picture in a box beside text: whoever covers up all the words still sees what it is
   about. The thing the brief asks for stands in the first screen, whole, before any introduction. Real content from the brief, never filler. Few
   sizes of type, with real jumps between them; nothing under 12 px. Draw with form, light and material (volume, overlap, a cast shadow, texture),
   never flat clip art. Words on the page never explain its own design. The phone has its own composition for 390 px, with the main thing in the
   first screen, and is not the desktop stacked or shrunk.
4. Motion explains or delights, is eased, and is still under prefers-reduced-motion. A picture taken at any moment from one second after loading
   shows the page's main thing whole and readable: nothing important waits, fades away or leaves for long. Usable by keyboard and by touch, with
   visible focus.
5. Look at it with `look`: at 1280x800 and at 390x800, and at 1.5, 5 and 9 seconds when it moves. Look like an art director who is hard to please:
   what is the eye drawn to first, and is that right? What looks cheap, crowded, empty, misaligned or generic? What is cut off or hard to read?
   Write down the three worst things, mend them, and look again; be ready to change the composition and not only details.
6. Everything the measurement in `look` names is mended, or you can say why it is right.
When you would show it to the best designer you know, answer without a tool call: DONE. An art director then looks at your pictures. Each result says
how much time is left."""
DIRECTOR = """You are an art director who hires, and hard to please. You see pictures of one page (1280 and 390 px wide, at 1.5 and 9 seconds after
loading) and the brief it was made for. You see it for the first time, as a visitor would; nobody tells you what was meant. Judge only what the
pictures show. First say in one sentence what the eye goes to first and what a visitor knows after five seconds. Then ask:
- Is the thing the brief asks for there, whole, in the first screen of both widths, at every moment? A page that is empty at some moment, or never
  shows what the brief promises, fails.
- Cover the words: is it still about this subject? Or a template (kicker line, panels, spaced small labels, cream and rust, near-black and amber)?
- Is the drawing rich in form, light and material, or flat clip art, a plain ball, plain boxes?
- What is tiny, faint, cut off, crowded, misaligned, empty, invented filler, or explained in words that the picture should show?
- Is the phone composed for itself?
Answer with the three to five changes that would raise it most, the biggest first, each as: what is wrong and where, and what to do instead,
concretely enough to build. Name a wrong composition as such: a page can deserve to be laid out anew. Last line: MARK n/10, where 5 is what most
pages get and 9 is work you would show others."""
CHOOSE = """You are an art director who hires. You see pictures of two pages, first A, then B, made from the same brief. Which is the better page: does what
the brief asks at every moment, has the right first thing to see, is beautiful and its own, has nothing broken or hard to read, holds up on the
phone? Say the strongest reason in a sentence. Last line: BETTER A or BETTER B."""
GIVEN = {"studio": r"\bkiln|\bpotter"}  # a brief whose subject the notes use as their example
SIZES, MOMENTS = ((1280, 800), (390, 800)), (1.5, 5, 9)
ROUNDS = 3  # how often a director's view sends the page back
NOTES = Path(__file__).resolve().parents[2] / "skills" / "playbooks" / "references" / "ui"


def shots(work, path, to, name):
    """Pictures of a page at both sizes and at three moments, and all a measurement found."""
    found = []
    for width, height in SIZES:
        for at in MOMENTS:
            png, note = sealed.look(work, path, width, height, at)
            if png:
                (to / f"{name}-{width}-{at:g}s.png").write_bytes(png)
            found += [f"{width}: {x}" for x in note.split("\n")[1:] if at == 1.5 and "found nothing wrong" not in x]
    return found


def notes(text, brief):
    """The craft notes without the sections that work the brief's own example: composition.md draws three layouts for Kilnroom and says which
    one the page has that a judge will see beside this one."""
    if (word := GIVEN.get(brief)) is None:
        return text
    return "".join(x for x in re.split(r"(?m)^(?=## )", text) if not re.search(word, x, re.I))


def cmd(p, args):
    from sampo import cli, fence, models
    what, only = args.run or "", list(getattr(args, "rest", None) or [])
    if what not in ("run", "sheet") or not args.model or set(only) - set(BRIEFS):
        raise cli.UsageError(f"sampo exam art run|sheet --model PROFILE [ID...]; the briefs: {', '.join(BRIEFS)}")
    on, why, _ = fence.status()
    if not on or not sealed.browser():
        raise cli.UsageError(f"the art exam draws pages in its sandbox, and that can't start here: {why if not on else 'no headless browser'}")
    profile = models.resolve(args.model)
    if not models.profile_unmetered(profile) and profile.get("own") is not True:
        raise cli.UsageError(f"{profile['name']} is a paid model: this exam runs on your own ones only")
    place = Path(p.dir) / "exam" / "art" / (re.sub(r"[^\w-]", "-", profile["name"]) + METHOD)
    other = Path(args.from_).resolve() if what == "sheet" and getattr(args, "from_", None) else None
    if other and (absent := [n for n in only or BRIEFS if not (other / n / "index.html").exists()]):
        raise cli.UsageError(f"{other} holds no page for {', '.join(absent)}: it needs ID/index.html for each brief")
    beside = place / f"with-{other.name if other else 'claude'}"  # never beside the model's own page: a judge would know the letter
    rows = []
    for name in only or BRIEFS:
        reference, brief = BRIEFS[name]
        here = place / name
        kept = json.loads((here / "run.json").read_text()) if (here / "run.json").exists() else None
        if what == "run" and (not kept or kept["ended"].startswith("error")):  # one the server ended is made again
            shutil.rmtree(here, ignore_errors=True)
            here.mkdir(parents=True)
            rows.append(make(here, name, brief, sealed.asker(profile, None)))
            print(json.dumps({k: v for k, v in rows[-1].items() if k != "found"}), flush=True)
        if what == "sheet" and (here / "index.html").exists():
            rows.append(pair(here, name, p.root, reference, other, beside / name))
    if what == "sheet":  # the key stands outside the folder a judge is given
        absent = [n for n in only or BRIEFS if n not in {r["brief"] for r in rows}]
        c.write_atomic(str(place / f"{beside.name}-key.json"), json.dumps({r["brief"]: r["claude"] for r in rows}, indent=1))
        return cli.out(args, rows, "\n".join(f"{r['brief']}: a {r['found_a']} and b {r['found_b']} finding(s); pictures in {beside / r['brief']}" for r in rows)
                       + (f"\nno page to show for {', '.join(absent)}" if absent else ""))
    return cli.out(args, rows, f"{len(rows)} page(s) made, in {place}")


def views(tree):
    """The page as a visitor meets it, early and late: a picture for each size and moment, named in words. Four in all: a server
    of ours takes no more in one question, and refused the director's first six."""
    out = []
    for width, height in SIZES:
        for at in (MOMENTS[0], MOMENTS[-1]):
            png, _ = tree.look("index.html", width, height, at)
            if png:
                out += [dict(type="text", text=f"{width} px wide, {at:g} s after loading:"),
                        dict(type="image_url", image_url=dict(url="data:image/png;base64," + base64.b64encode(png).decode()))]
    return out


def judged(ask, log, system, content, seed):
    """One answer of a fresh eye, which sees pictures and the brief and nothing of the work behind them."""
    messages = [dict(role="system", content=system), dict(role="user", content=content)]
    got = ask(messages, 400, temperature=0.3, seed=seed)
    log(dict(event="answer", kind="director", **got))
    if not got["reply"].strip():  # it thought until its room was gone: it answers from its notes
        messages += [dict(role="assistant", content="(notes) " + got.get("thinking", "")[-6000:]), dict(role="user", content="Answer now.")]
        got = ask(messages, 400, temperature=0.3, seed=seed + 1, think=False)
        log(dict(event="answer", kind="director", **got))
    return got["reply"].strip()


def late(seen):
    """Of views(), the late picture of each size that could be taken, each after its words."""
    return [x for words, picture in zip(seen[::2], seen[1::2]) if words["text"].endswith(f", {MOMENTS[-1]:g} s after loading:") for x in (words, picture)]


def best(ask, log, brief, shown):
    """Which page to keep: the last one, unless an earlier one is chosen over it in both orders."""
    keep = len(shown) - 1
    for n in range(len(shown) - 2, -1, -1):
        won = 0
        for turn, (a, b) in enumerate(((n, keep), (keep, n))):
            said = judged(ask, log, CHOOSE, [dict(type="text", text="The brief\n" + brief + "\n\nPage A"), *late(shown[a]),
                                             dict(type="text", text="Page B"), *late(shown[b])], 700 + 10 * n + turn)
            won += re.findall(r"BETTER\W+([AB])\b", said)[-1:] == ["AB"[turn]]
        if won == 2:
            keep = n
    return keep


def make(here, name, brief, ask):
    """One page: made, seen by a director who knows only its pictures, mended, and the best of its states kept."""
    from sampo import models
    failed = (models.ModelError, OSError, RuntimeError, ValueError)
    log, began = sealed.Record(here / "events.jsonl"), time.monotonic()
    guides = sorted(x.name for x in NOTES.glob("*.md") if x.name not in ("INDEX.md", "terminal-ui.md"))
    pages, shown, marks, stop, kept = [], [], [], "done", 0
    with tempfile.TemporaryDirectory(dir=here) as d:
        work, tmp = Path(d) / "repo", Path(d) / "tmp"
        (work / "guide").mkdir(parents=True)
        tmp.mkdir()
        for x in guides:
            (work / "guide" / x).write_text(notes((NOTES / x).read_text(encoding="utf-8"), name), encoding="utf-8")
        tree = sealed.Folder(work, lambda work, command: sealed.jail(work, command, tmp=tmp))
        end = began + SECONDS
        messages = [dict(role="system", content=SYSTEM.replace("{root}", tree.root).replace("{guides}", ", ".join(guides))),
                    dict(role="user", content="The brief\n" + brief)]
        try:
            for _ in range(10):
                limit = min(end, max(time.monotonic() + 600, began + SECONDS * (len(pages) + 2) / (ROUNDS + 2)))  # each round has its share of the time
                got = sealed.talk(messages, tree, ask, log, limit, time.monotonic, 120, "art", 42 + len(messages), 0.6, tools=[*sealed.TOOLS, sealed.LOOK])
                page = tree.read("index.html")
                if page is None and end - time.monotonic() < 120:
                    stop = got.get("stop", "no page")
                    break
                if page is None or "stop" not in got and not re.search(r"\bDONE\b", got["reply"]):
                    messages.append(dict(role="user", content="Go on with a tool, or answer DONE when index.html is there and as good as you can make it."))
                    continue
                pages.append(page)
                shown.append(views(tree))
                if len(pages) > ROUNDS or end - time.monotonic() < 900:
                    break
                said = judged(ask, log, DIRECTOR, [dict(type="text", text="The brief\n" + brief), *shown[-1]], 500 + len(pages))
                marks += re.findall(r"MARK\W+(\d+(?:\.\d+)?)", said)[-1:]
                messages.append(dict(role="user", content="An art director who saw only your pictures and the brief says:\n\n" + said + "\n\nThat is what a visitor "
                                     "sees. Mend it in the order given; where the composition is named as wrong, lay it out anew. Look again at both sizes "
                                     "and all three moments, then answer DONE."))
            kept = best(ask, log, brief, shown) if len(pages) > 1 else 0
        except failed as e:
            stop, page = f"error: {str(e)[:200]}", tree.read("index.html")
            pages = pages or ([page] if page is not None else [])
            kept = max(0, len(pages) - 1)
        for n, text in enumerate(pages):
            (here / f"round-{n + 1}.html").write_text(text, errors="surrogateescape")
        page = pages[kept] if pages else None
        if page is not None:
            (here / "index.html").write_text(page, errors="surrogateescape")
    row = dict(brief=name, ended=stop, seconds=round(time.monotonic() - began), size=len(page or ""), pages=len(pages), kept=kept + 1, marks=marks, **log.spent,
               outside=len(re.findall(r"""(?:src|href)\s*=\s*["']?https?:|@import|url\(\s*["']?https?:""", page or "")))
    row["found"] = shots(here, "index.html", here, "mine") if page else ["no page"]
    c.write_atomic(str(here / "run.json"), json.dumps(row, indent=1))
    return row


def pair(here, name, root, reference, other, to):
    """Both pages as pictures a and b in `to`; which one is Claude's (or the other maker's) is only in the key."""
    to.mkdir(parents=True, exist_ok=True)
    if other:
        reference, data = "index.html", (other / name / "index.html").read_bytes()
    else:
        shown = subprocess.run(c.git_argv(root, "show", "HEAD:" + reference), capture_output=True, timeout=60)
        if shown.returncode:
            from sampo import cli
            raise cli.UsageError(f"this repository has no {reference}: the pages to compare with are Sampo's own")
        data = shown.stdout
    order = random.Random(os.urandom(8)).sample(("claude", "model"), 2)  # the two makers' labels (a list like this reads as an argv)
    counts = {}
    for letter, who in zip("ab", order):
        with tempfile.TemporaryDirectory() as d:
            file = "page.html"  # a drawing too: only a page is measured
            Path(d, file).write_bytes((b"<!doctype html><meta charset=utf-8><style>body{margin:0}svg{display:block;max-width:100%;height:auto}</style>" if
                                       reference.endswith(".svg") else b"") + data if who == "claude" else (here / "index.html").read_bytes())
            counts[letter] = len(shots(d, file, to, letter))
    return dict(brief=name, claude="ab"[order.index("claude")], found_a=counts["a"], found_b=counts["b"])
