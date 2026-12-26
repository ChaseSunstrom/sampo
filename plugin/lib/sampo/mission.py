"""fm mission (T-0375): the mission and brainstorm seeds for an open-ended or exhaustive request, composed from the project
itself, so nobody has to hand-write the "finish everything, map every capability, make it beautiful everywhere,
verify on the real path, clean up, recurse until dry" prompt again. It writes two files under research/: the mission
(pillars, surfaces, lenses, the exact fm ideas line) and the pack fm ideas reads (the user's words, the project, the
open work)."""
import json
import os
import re
import shlex
import time

from sampo import core as c
from sampo import ideas as sideas

# surface → what in `git ls-files` says the project has it
SURFACES = {
    "web UI": re.compile(r"^(?!(.*/)?(docs?|tests?|examples?)/).*\.(svelte|vue|tsx|jsx|html|css|scss)$"),
    "mobile app": re.compile(r"(^|/)(android|ios)/|AndroidManifest\.xml$|(^|/)pubspec\.yaml$|\.xcodeproj/"),
    "desktop app": re.compile(r"(^|/)src-tauri/|(^|/)electron[^/]*\.(js|ts)$|\.desktop$"),
    "server": re.compile(r"(^|/)(Dockerfile|docker-compose[^/]*\.ya?ml|compose[^/]*\.ya?ml)$|\.service$"),
    "car or embedded": re.compile(r"(^|/)(car|hud|firmware|embedded)/|\.ino$"),
}
_AI = re.compile(r"\b(anthropic|openai|ollama|llama|langchain|claude|whisper|transformers|litellm)\b", re.I)
_DEPS = re.compile(r"(^|/)(requirements[^/]*\.txt|pyproject\.toml|package\.json|Cargo\.toml|go\.mod|build\.gradle(\.kts)?)$")
CLIENTS = ("web UI", "mobile app", "desktop app", "car or embedded")


# T-3315: the project's own collections (idea lists, checklists, rule sets, stages, templates), judged against their siblings
_ITEMS = (".md", ".json", ".yaml", ".yml", ".toml", ".csv")
_NOT_ITEMS = re.compile(r"(^|/)(\.[^/]+|node_modules|vendor|third_party|dist|tests?|fixtures?|locales?|i18n|migrations)/|"
                        r"(^|/)(package(-lock)?|tsconfig[^/]*|composer)\.json$")
_ENTRY = re.compile(r"(?m)^\s*(?:[-*+]|\d+[.)])\s+\S|^\|(?![\s|:-]*$)")
FAMILY, CATALOGS, THIN_NAMED, READ_FILES = 4, 6, 4, 600  # siblings that make a family; families and thin members named; files read


def _entries(path):
    """How many items one list file holds: those of a JSON list or object, a CSV's lines, else bullets, numbers and table rows."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read(300_000)
        if path.endswith(".json"):
            got = json.loads(text)
            inner = [v for v in got.values() if isinstance(v, (list, dict))] if isinstance(got, dict) else []
            return len(inner[0]) if len(inner) == 1 else len(got) if isinstance(got, (list, dict)) else 0
        return text.count("\n") if path.endswith(".csv") else len(_ENTRY.findall(text))
    except (OSError, ValueError, RecursionError):
        return 0


def catalogs(root):
    """T-3315: [(where, what, median, {thin member: size})]: sibling collections of which some hold a third of what their
    siblings usually hold, or less: folders of like files side by side, and list files of one kind in one folder. A question
    for the reader ("do we want more than this?"), not a verdict. Most uneven first; a project without families: none."""
    files = c.git_paths(c._git(root, "ls-files", "-z", timeout=10, fail=None))
    if files is None:  # as surfaces(): "no thin collection" is not known of a repo git could not list
        raise c.PolicyError("catalogs: git could not list the repo's files. Retry.", then="git status")
    folders, lists = {}, {}
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        if ext not in _ITEMS or _NOT_ITEMS.search(f) or "/" not in f:
            continue
        folder, name = f.rsplit("/", 1)
        parent, _, leaf = folder.rpartition("/")
        family = folders.setdefault((parent, ext), {})
        family[leaf] = family.get(leaf, 0) + 1
        lists.setdefault((folder, ext), []).append(name)
    rows, read = [(parent or ".", f"folders of {ext} files", sizes) for (parent, ext), sizes in folders.items()], 0
    for (folder, ext), names in sorted(lists.items(), key=lambda x: (-len(x[1]), x[0])):
        names = names[:READ_FILES - read]
        if len(names) >= FAMILY:
            read += len(names)
            rows.append((folder, f"{ext} lists", {n: k for n in names if (k := _entries(os.path.join(root, folder, n)))}))
    out = []
    for where, what, sizes in rows:
        median = sorted(sizes.values())[len(sizes) // 2] if len(sizes) >= FAMILY else 0
        thin = {n: k for n, k in sorted(sizes.items(), key=lambda x: (x[1], x[0])) if median >= 6 and k * 3 <= median}
        if thin:
            out.append((where, f"{len(sizes)} {what}", median, thin))
    return sorted(out, key=lambda r: (-sum(r[2] - k for k in r[3].values()), r[0]))[:CATALOGS]


def _catalog_line(row):
    where, what, median, thin = row
    more = f" and {len(thin) - THIN_NAMED} more" if len(thin) > THIN_NAMED else ""
    named = ", ".join(f"{n} {k}" for n, k in list(thin.items())[:THIN_NAMED])
    return c.fit(c.plain(f"{where}: {what}, usually {median} items; thin: {named}{more}"), 200)


def surfaces(root):
    """The kinds of thing the project ships, from its tracked files and dependency lists."""
    files = c.git_paths(c._git(root, "ls-files", "-z", timeout=10, fail=None))
    if files is None:  # decision: which surfaces apply (lenses, checks, the product check), so an unlisted repo refuses
        raise c.PolicyError("surfaces: git could not list the repo's files. Retry.", then="git status")
    found = [name for name, rx in SURFACES.items() if any(rx.search(f) for f in files)]
    for f in (f for f in files if _DEPS.search(f)):
        try:
            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                if _AI.search(fh.read(200_000)):
                    found.append("AI and agents")
                    break
        except OSError:
            continue
    return found


def lenses(found):
    """fm ideas' defaults plus the lenses this project's surfaces call for."""
    extra = []
    if any(s in found for s in CLIENTS):
        extra.append("beautiful UI and motion")
    if sum(s in found for s in CLIENTS + ("server",)) >= 2:
        extra.append("every device and surface")
    if "AI and agents" in found:
        extra += ["agents of agents", "privacy and local-first"]
    elif "mobile app" in found:
        extra.append("privacy and local-first")
    return list(dict.fromkeys(sideas.DEFAULT_LENSES + extra))


def pillars(found, friction=(), thin=()):
    ui = any(s in found for s in CLIENTS)
    out = ["Finish the open queue and inbox first, independent tasks in parallel builder lanes on the cheapest model "
           "that can; never idle while a gate, build, pipeline or review runs.",
           "Capability map: name the best products in this space, list everything they do, mark what this project "
           "has, half-has or lacks; every sensible gap becomes a task.",
           "Super recursive brainstorm with the lenses below (--rounds 4 --deepen 3); show the user every idea on a "
           "checklist page with build/skip marks before skipping any; build almost all in rounds; brainstorm again "
           "past them (--seen) until it comes back dry."]
    out.append("Question the project's own framework (T-3315): for every catalog, checklist, rule set, stage and measure it keeps, "
               "ask whether its user would want more than it holds and what a fuller one has; a size nobody chose is a gap"
               + (f". Start with the {len(thin)} listed as thin beside their siblings." if thin else "."))
    if ui:
        out.append("UI and motion on every surface (" + ", ".join(s for s in found if s in CLIENTS) + "): one design "
                   "language, empty/loading/error states, transitions and states that move; screenshot every screen "
                   "before and after and fix what looks off.")
    out.append("Verify on the real path for each surface, not only in tests" + (" (the device, the browser, the car)"
                                                                                if ui else "") + ".")
    if "AI and agents" in found or "mobile app" in found:
        out.append("Privacy and local-first: nothing leaves the owner's network without an explicit setting or "
                   "approval; prefer local engines; list what still needs the cloud and why.")
    out.append("Clean up as you go; end with a repo sweep (code, docs, briefs, settings, environment, dead or replaced "
               "functionality: playbooks/clean/repo-sweep.md).")
    for area, _title, words in friction:  # T-7819: a captured complaint becomes a pillar that lands as it goes
        out.append(f"Land the user's friction with {area} as it goes — \"{words}\": each lane merges when its own verify "
                   "is green; one lane's failure never holds the rest, so the queue keeps moving while it is fixed.")
    out.append("In full autonomy ask nothing mid-run; what only the user can do goes in the final report.")
    return out


# T-3979: each pack section's cap, so the pack stays under sideas.PACK_WORDS (the 4,700-5,000-word packs of T-1331 and
# T-1382 paid for every lens and round): the README's first words, the newest commits and open work, the steers, the
# user's own words. compose() fails loud when the capped pack is still over the target.
README_WORDS, COMMITS, OPEN_WORK, STEERS, VOICE = 120, 5, 15, 20, 8
MAPPED_WORDS, COMMIT_CHARS, SURFACE_CHARS = 150, 110, 200  # T-6696: the mapped block, commit lines, surfaces line too
FRICTION, FRICTION_CHARS = 6, 180  # T-7819: how many captured complaints the pack names and each one's words, newest first


def _readme(root, words=README_WORDS):
    for name in ("README.md", "README.rst", "README.txt", "README"):
        try:
            with open(os.path.join(root, name), encoding="utf-8", errors="replace") as f:
                return " ".join(f.read(20_000).split()[:words])
        except OSError:
            continue
    return ""


_FRIC_NOTE = re.compile(r"(?m)^\(the user's friction with [^\n]*\n?")  # T-7819: Sampo's own capture note, not the user's words


def _friction(p, cap=FRICTION):
    """The project's open, friction-marked briefs (T-7819), newest first, as (area, title, words): the user's complaint
    with Sampo that fm mission and the ideas pack name. Words are the user's own, Sampo's capture note stripped; the area
    is recomputed from those words so the note's 'fm mission' never mislabels a complaint that names no command."""
    rows = []
    for b in c.load_briefs(p):
        if b.status in c.CLOSED or not b.meta.get("friction_at"):
            continue
        words = " ".join(_FRIC_NOTE.sub("", re.sub(r"(?m)^> ?", "", b.section("Raw request") or "")).split())
        area = c.friction_area(words) if words else c.friction_area(b.title)
        rows.append((b.meta.get("friction_at") or "", area, c.fit(c.plain(b.title), 110), c.fit(words, FRICTION_CHARS)))
    rows.sort(key=lambda r: r[0], reverse=True)  # newest complaint first
    return [(area, title, words) for _, area, title, words in rows[:cap]]


def compose(p, request=""):
    """{path, pack, surfaces, lenses, ideas, mission} — the files written under the project's research/."""
    from sampo import map as smap
    found = surfaces(p.root)
    chosen = lenses(found) + ["blind spots"] * bool(sideas.misses(p))  # T-2076
    briefs = c.load_briefs(p)
    open_work = [b for b in briefs if b.status not in c.CLOSED]
    thin = [_catalog_line(r) for r in catalogs(p.root)]  # T-3315: where the project's own collections may want more
    friction = _friction(p)  # T-7819: the user's captured complaints, for the pack block and a pillar each
    log = [c.fit(line, COMMIT_CHARS) for line in c._git(p.root, "log", f"-{COMMITS}", "--format=%s").splitlines() if line.strip()]
    try:
        mapped = " ".join((smap.compact(p, 600) or "").split()[:MAPPED_WORDS])
    except Exception:
        mapped = ""
    rules = c.standing_rules(p)
    pack = "\n".join(
        [f"# Context pack — {os.path.basename(p.root)}", "", "## The request", request or "(none given: improve the "
         "project in every way that matters to its user)", "", "## The project", _readme(p.root) or "(no README)", "",
         c.fit(f"Surfaces: {', '.join(found) or 'library or CLI'}", SURFACE_CHARS), mapped, "", "## Recent commits",
         *log, "",
         "## Open work", *[f"- {b.id} {b.type} {b.tier} {b.status}: {c.fit(b.title, 110)}" for b in open_work[:OPEN_WORK]],
         *(["", "## The user's friction", *[f"- {area}: {words}" for area, _t, words in friction]] if friction else []),
         *(["", "## Thin beside their siblings (do we want more than this?)", "", *[f"- {x}" for x in thin]] if thin else []),
         "", "## The user's standing rules (steers)", "", "The user's steers, each still in force, as sessions recorded them "
         "from the user's messages (T-2160):", "", *[c.fit(" ".join(r.split()), 300) for r in rules[:STEERS]],
         *([f"- ({len(rules) - STEERS} more steers in the project's record)"] if len(rules) > STEERS else [])]
    ) + sideas.user_voice(p, n=VOICE)
    words = len(pack.split())
    if words > sideas.PACK_WORDS:  # T-3979: fail loud past the target, never a silent 5,000-word pack
        from sampo import cli
        raise cli.UsageError(f"the mission pack is {words} words, over its {sideas.PACK_WORDS}-word target even trimmed: "
                             "shorten the request, the README's first section, the open work or the standing rules")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    folder = os.path.join(p.dir, "research")
    os.makedirs(folder, exist_ok=True)
    pack_path, path = (os.path.join(folder, f"mission-{stamp}{x}.md") for x in (".pack", ""))
    ideas = (f"fm ideas --pack {shlex.quote(pack_path)} --rounds 4 --deepen 3 "
             + " ".join(f"--lens '{lens}'" for lens in chosen))
    mission = "\n".join(
        [f"# Mission — {os.path.basename(p.root)}", "", f"Request: {request or '(open-ended)'}", "",
         f"Surfaces found: {', '.join(found) or 'library or CLI'}", "", "## Pillars",
         *[f"{i}. {x}" for i, x in enumerate(pillars(found, friction=friction, thin=thin), 1)], "", "## Brainstorm seeds",
         *[f"- {lens}" for lens in chosen], "", "## Run", ideas, "", f"Pack: {pack_path}", "", pack])
    pack, mission = c.redact(pack), c.redact(mission)  # what's saved and what's printed alike
    with c.lock(p.dir):
        c.write_atomic(pack_path, pack + "\n")
        c.write_atomic(path, mission + "\n")
    return {"path": path, "pack": pack_path, "surfaces": found, "lenses": chosen, "ideas": ideas, "mission": mission}


def cmd_mission(args):
    from sampo import cli
    p = cli.resolve(args)
    res = compose(p, args.request or "")
    return cli.out(args, res, res["mission"] + f"\n\nSaved: {res['path']}")
