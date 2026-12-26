"""sampo page atlas (T-14708): a visual dictionary of what Sampo can be asked for. Each entry is a picture, a name, what it
is and a sentence to copy. The looks, backdrops and effects come from their own cards, so a new card has an entry with no
edit here; atlas.json holds the hand-written words (a better sentence, search words, the eras, materials and working words)
and atlas.html the page. `--find "dots that dodge the mouse"` searches the same entries from the command line."""
import json
import os
import re
import sys
import unicodedata

from sampo import core as c
from sampo import page, taste

LIB = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))
TEMPLATE, WORDS = os.path.join(LIB, "atlas.html"), os.path.join(LIB, "atlas.json")
LOOKS = taste.LOOKS
EFFECTS = os.path.join(os.path.dirname(LIB), "skills", "playbooks", "references", "ui", "templates")
MARK = "<!-- sampo page atlas (T-14708):"
KINDS = {"looks": "look-", "backdrops": "shader-", "effects": "effect-"}  # field -> its cards' prefix
PLAIN = {"surface": "#FFFFFF", "text": "#222222", "text-muted": "#666666", "border": "#DDDDDD", "accent": "#1F5FBF",
         "on-accent": "#FFFFFF"}  # what stands in for a colour that a look card leaves out
SHOWN = 8  # matches the command line prints; the page shows up to 24


def _suits(body):
    """(good for, not for) from a card's Suits section."""
    good, _, bad = " ".join(taste.section(body, "Suits").split()).partition("Not for: ")
    return good.strip(), bad[:1].upper() + bad[1:].strip()


def _read(folder, name):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return f.read()


def _card_entry(field, name):
    """What a look or shader card says about itself, in an entry's shape."""
    head, _, body = _read(LOOKS, name + ".md").partition("\n---\n")
    title = re.search(r'(?m)^title:\s*"?(?:Look|Shader):\s*([^"\n]+)', head)
    tags, related = (re.search(rf"(?m)^{k}:\s*\[([^\]]*)\]", head) for k in ("tags", "related"))
    lead = next((x.strip() for x in body.splitlines() if x.strip()), "")
    title = title.group(1).strip() if title else name
    good, bad = _suits(body)
    entry = {"f": field, "s": name[len(KINDS[field]):], "n": title, "d": re.sub(r"\s*\(.*?\)", "", lead),
             "p": f"Use the {title} {'look' if field == 'looks' else 'backdrop'} here: {lead[:1].lower()}{lead[1:]}",
             "k": " ".join(t.strip() for t in (tags.group(1) if tags else "").split(",")[2:]) or title.lower(),
             "r": [re.sub(r"^(?:look|shader|effect)-", "", x.strip()) for x in (related.group(1) if related else "").split(",")],
             "x": {"use": good, "not": bad}}
    if field == "looks":
        roles = {k[2:]: v for k, v in page.ROLE.findall(taste.section(body, "Palette"))}
        entry["pal"] = roles
        entry["x"].update(h=[title, "Look"], b="Open", l=[[k.capitalize(), v] for k, v in roles.items()
                                                          if k in ("surface", "text", "accent")])
    else:
        code = re.search(r"(?s)```glsl\n(.*?)```", body)
        entry["glsl"] = code.group(1) if code else ""
        entry["x"].update(t=title, c="#FFFFFF", u=_uniforms(taste.section(body, "Sketch")))
    return entry


def _uniforms(sketch):
    """A shader card's preset (`uHem=0.42 uSky=0.03,0.04,0.09`) as the page sets it: a colour as #RRGGBB."""
    out = {}
    for name, value in re.findall(r"\b(u[A-Z]\w*)=([-\d.,]+)", sketch):
        v = [float(x) for x in value.strip(",").split(",")]
        out[name] = (v[0] if len(v) == 1 else v if len(v) != 3 else
                     "#" + "".join(f"{round(max(0.0, min(1.0, x)) * 255):02X}" for x in v))
    return out


def _effect_entry(name):
    """An effect template's title and the first sentence of its opening comment."""
    text = _read(EFFECTS, name + ".html")[:6000]
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    title = " ".join(title.group(1).split()) if title else name[7:].replace("-", " ").capitalize()
    said = re.search(r'<!--.*?Card:[^"]*"[^"]*"\.\s*(.*?)-->', text, re.S)
    line = re.split(r"(?<=\.)\s", " ".join(said.group(1).split()), maxsplit=1)[0] if said else title
    return {"f": "effects", "s": name[7:], "n": title, "d": line, "p": f"Add the {title} effect here: {line[:1].lower()}{line[1:]}",
            "k": name[7:].replace("-", " "), "r": [], "x": {"pal": ""}}


def words():
    with open(WORDS, encoding="utf-8") as f:
        return json.load(f)


def entries(data=None, gone=None):
    """Every entry, field by field: the hand-written ones first, each filled from its card, then the cards without one.
    `gone` collects the cards that atlas.json has words for and that are no longer there (deleted or renamed)."""
    data = data or words()
    cards = {}
    for field, prefix in KINDS.items():
        folder, end = (EFFECTS, ".html") if field == "effects" else (LOOKS, ".md")
        for n in sorted(os.listdir(folder)):
            if n.startswith(prefix) and n.endswith(end):
                name = n[:-len(end)]
                cards[field, name[len(prefix):]] = _effect_entry(name) if field == "effects" else _card_entry(field, name)
    out = []
    for e in data["entries"]:
        own = cards.pop((e["f"], e["s"]), None)
        if e["f"] in KINDS and own is None:
            if gone is not None:
                gone.append(KINDS[e["f"]] + e["s"])
            continue
        own = own or {}
        x = {**own.get("x", {}), **e["x"]}
        out.append({**own, **e, "d": e["d"] or x.pop("d", "") or own.get("d", ""), "x": x})
    out += cards.values()
    out.sort(key=lambda e: list(data["fields"]).index(e["f"]))  # stable: the order above holds inside a field
    known = set()
    for e in out:
        e["id"] = KINDS[e["f"]] + e["s"] if e["f"] in KINDS else ""  # its card; none for an era, a material, a working word
        if e["s"] in known:  # a new effect named as a look is (effect-lido): the page finds an entry by this name
            e["s"] = e["id"] or f"{e['f']}-{e['s']}"
        known.add(e["s"])
    looks = [e["s"] for e in out if e["f"] == "looks"]
    for e in out:
        if e["f"] == "looks":
            e["pal"] = {**PLAIN, **e["pal"]}
        e["r"] = [r for r in dict.fromkeys(e["r"]) if r in known and r != e["s"]]
        if e["f"] == "effects" and e["x"].get("pal") not in looks:
            e["x"]["pal"] = looks[0]  # the colours its picture wears
    return out


# The search, as the page's script has it (atlas.html between its two "search" comments): a test runs both on the same asks.
def _stem(w):
    return re.sub(r"(ing|ies|es|ed|s)$", "", w) if len(w) > 4 else w


def _words(text, stop):
    text = "".join(ch for ch in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.category(ch).startswith("M"))
    text = "".join(ch if unicodedata.category(ch)[0] in "LN" else " " for ch in text)
    return [w for w in text.split() if w not in stop]


def find(ask, found=None, data=None, limit=24):
    """The entries that answer a description, best first."""
    data = data or words()
    stop, syn, scored = set(data["stop"]), data["syn"], []
    asked = _words(ask, stop)
    for e in (found if found is not None else entries(data)) if asked else ():
        sets = []
        for text, weight in ((e["n"], 9), (e["k"], 5), (e["d"], 3),
                             (f"{e['x'].get('use') or ''} {e['p']} {data['fields'][e['f']][0]}", 1)):
            has = set()
            for w in _words(text, stop):
                has.add(_stem(w))
                if w in syn:
                    has.add(_stem(syn[w]))
            sets.append((has, weight))
        total = hits = 0
        for w in asked:
            a = _stem(w)
            b, best = _stem(syn[w]) if w in syn else a, 0
            for has, weight in sets:
                if a in has or b in has:
                    best = max(best, weight)
                elif len(a) > 2 and any(x.startswith(a) or len(x) > 4 and a.startswith(x) for x in has):
                    best = max(best, weight * .6)
            hits += best > 0
            total += best
        score = total * (hits / len(asked))
        if score >= 1.5:
            scored.append((score, e))
    return [e for _, e in sorted(scored, key=lambda s: -s[0])[:limit]]


def html(found=None, data=None):
    data = data or words()
    found = entries(data) if found is None else found
    with open(TEMPLATE, encoding="utf-8") as f:
        text = f.read()
    carried = {"fields": data["fields"], "entries": found, "how": data["how"], "stop": data["stop"], "syn": data["syn"]}
    return text.replace("__COUNT__", str(len(found))).replace("__DATA__", page.embed(carried))


def cmd(p, args):
    from sampo import cli
    if args.catalogue or args.picks or args.url:
        raise cli.UsageError("sampo page atlas takes --out or --find: it shows Sampo's cards, not a catalogue")
    if args.find is not None and args.out:
        raise cli.UsageError("sampo page atlas takes --out or --find, not both: --find prints its answers")
    data, gone = words(), []
    every = entries(data, gone)
    if gone:
        print(f"sampo page atlas: no card for {', '.join(gone)}: rename or remove the words in {WORDS}", file=sys.stderr)
    if args.find is not None:
        got = [{"id": e["id"] or e["s"], "name": e["n"], "field": data["fields"][e["f"]][0], "what": e["d"], "say": e["p"]}
               for e in find(args.find, every, data, limit=SHOWN)]
        return cli.out(args, {"found": got}, "\n".join(f"{g['name']} ({g['id']})\n  {g['what']}\n  Say: {g['say']}" for g in got)
                       or "Nothing close: try plainer words, such as what it does or what it looks like")
    path = page._out(args, os.path.join(p.dir, "atlas.html"), MARK)
    c.write_atomic(path, html(every, data))
    return cli.out(args, {"path": path, "entries": len(every)},
                   f"Wrote {path}: {len(every)} entries, each with a picture and a sentence to copy\n"
                   f"Publish (main thread): Artifact file_path {path}, no capabilities")
