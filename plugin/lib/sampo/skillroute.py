"""T-3877: routing for the skills a project writes under .claude/skills (what `fm new skill` makes). They are routed the way
Sampo's own skills are: a request goes to the one skill whose description shares the most words with it, and only when
that lead is strict (test_docs ranks Sampo's corpus the same way). A project's requests live in its routing file,
.sampo/skill_triggers.json, {skill: [requests]}, and are loaded beside Sampo's corpus (plugin/tests/fixtures/
skill_requests.json). measure() reports each origin's rows apart, so a project's hits and misses read on their own."""
import json
import os
import re

from sampo import core as c

TRIGGERS = os.path.join(".sampo", "skill_triggers.json")
SAMPO_CORPUS = os.path.join(c.PLUGIN_ROOT, "tests", "fixtures", "skill_requests.json")
_STOP = frozenset("a an and are as at be by do for from have i in is it its me my of on or the this that to up we what when "
                  "whenever with you your use about into out not so than then them there these they".split())  # test_docs'


def _words(text):
    return {w.rstrip("s") for w in re.findall(r"[a-z]{2,}", str(text or "").lower()) if w not in _STOP}


def _frontmatter(path):
    from sampo import doctor  # the one frontmatter reader (doctor's; imported here, not at load, as doctor is large)
    return doctor._frontmatter(path) or {}


def _skill_descriptions(folder):
    """{name: description} for each SKILL.md under folder that the model may invoke (disable-model-invocation: true is not)."""
    out = {}
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        fm = _frontmatter(path)
        if fm.get("disable-model-invocation") != "true":
            out[name] = fm.get("description", "")
    return out


def project_skills(root):
    """{name: description} for the skills the project writes under .claude/skills."""
    return _skill_descriptions(os.path.join(root, ".claude", "skills"))


def _read_routing(path, strict=False):
    """The routing file as {skill: [requests]}. A missing file is empty; a damaged one is empty too, unless strict (then it
    raises, so a writer never replaces rows it could not read)."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        if strict:
            raise
        return {}
    if not isinstance(data, dict):
        if strict:
            raise ValueError(f"{path} holds no {{skill: [requests]}} object")
        return {}
    return data


def project_rows(root):
    """[("project", skill, request)] from the project's routing file, in the order it lists them."""
    data = _read_routing(os.path.join(root, TRIGGERS))
    return [("project", str(name), str(req)) for name, reqs in data.items() if isinstance(reqs, list)
            for req in reqs if str(req).strip()]


def sampo_rows():
    """[("sampo", skill, request)] from Sampo's own corpus."""
    data = _read_routing(SAMPO_CORPUS)
    return [("sampo", str(name), str(req)) for name, reqs in data.items() if isinstance(reqs, list)
            for req in reqs if str(req).strip()]


def route(request, skills):
    """The one skill ({name: description}) whose description shares the most words with the request, or None when no
    word is shared or the top two tie."""
    w = _words(request)
    scored = sorted(((len(w & _words(d)), n) for n, d in skills.items()), reverse=True)
    if not scored or scored[0][0] == 0 or (len(scored) > 1 and scored[1][0] == scored[0][0]):
        return None
    return scored[0][1]


_ROUTING_LIMIT = 64 * 1024  # the prompt hook reads the routing file on each prompt: a bigger one is named as damaged, not read
_PLAIN_NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")


def prompt_skill(request, root):
    """T-3868: the project skill a prompt names: the one whose trigger rows share the most words with the request, when it is
    installed (its SKILL.md is read, nothing is walked) and the model may invoke it, and no other ties it. None otherwise,
    including for a damaged or oversized routing file."""
    try:
        if os.path.getsize(os.path.join(root, TRIGGERS)) > _ROUTING_LIMIT:
            return None
    except OSError:
        return None
    w = _words(request)
    best = {}
    for _, name, req in project_rows(root):
        if _PLAIN_NAME.fullmatch(name):
            best[name] = max(best.get(name, 0), len(w & _words(req)))
    ranked = sorted(((score, name) for name, score in best.items() if score), reverse=True)
    if not ranked or (len(ranked) > 1 and ranked[1][0] == ranked[0][0]):
        return None
    path = os.path.join(root, ".claude", "skills", ranked[0][1], "SKILL.md")
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = f.read(4096)  # the frontmatter is at the top
    except OSError:
        return None
    return None if re.search(r"^disable-model-invocation:\s*true\s*$", head, re.M) else ranked[0][1]


def measure(root):
    """{origin: {rows, hits, misses}} for Sampo's rows and the project's, each scored against every skill known here
    (Sampo's and the project's descriptions together). misses lists [skill, request, routed to]. clashes names a project
    skill that has the same name as a Sampo skill: it takes the routing there, so the report names it."""
    sampo = _skill_descriptions(os.path.join(c.PLUGIN_ROOT, "skills"))
    mine = project_skills(root)
    skills = {**sampo, **mine}
    report = {origin: {"rows": 0, "hits": 0, "misses": []} for origin in ("sampo", "project")}
    report["clashes"] = sorted(set(sampo) & set(mine))
    for origin, name, req in sampo_rows() + project_rows(root):
        if name not in skills:  # a user-only or removed skill is not ranked (test_docs)
            continue
        r = report[origin]
        r["rows"] += 1
        got = route(req, skills)
        if got == name:
            r["hits"] += 1
        else:
            r["misses"].append([name, req, got])
    return report


def seed(root, name):
    """Adds the new skill's empty row to the project's routing file; rows already there are never replaced, and a damaged
    file raises rather than being written over. A routing folder or file that is a link out of the project raises too
    (T-3877 review). The write is atomic, so a crash leaves the old file. Returns the file's path."""
    path = os.path.join(root, TRIGGERS)
    folder = os.path.dirname(path)
    if os.path.islink(path) or (os.path.lexists(folder) and
                                os.path.realpath(folder) != os.path.join(os.path.realpath(root), ".sampo")):
        raise ValueError(f"{folder} is a link out of the project; the routing file is never written through one")
    os.makedirs(folder, exist_ok=True)
    with c.lock(folder):  # T-13955: two seeds at once each read the file before either wrote, so one row was lost
        data = _read_routing(path, strict=True)
        if name in data:
            return path
        data[name] = []
        c.write_atomic(path, json.dumps(data, indent=2, sort_keys=True) + "\n")
    return path
