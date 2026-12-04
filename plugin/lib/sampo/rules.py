"""T-10638: the rule index. `sampo rules PATH...` prints, per path, the repo-shape rules the path touches: the test class
that holds the rule, what it requires and the list or file a change owes an edit to. The index is read from the
repo-shape test modules (core.REPO_SHAPE) at call time, by their syntax trees: nothing here is imported or run from them,
and nothing is written by hand that a test also holds, so it cannot drift from them (a rule renamed, a list moved or a
pattern changed shows as an entry that is missing, which test_rules_index turns red).

Each kind has one extractor (RULES): it reads its lists, patterns and limits out of the test module's tree, or gives
None when the shape it expects is gone. A path matches a kind by its name (and, where the rule is about content, by the
text given or read); the match says what the path owes. Structured rules only: a module-level list, set or table of names
in a repo-shape module is either claimed by an extractor or listed in NOT_A_RULE with its reason (unindexed())."""
import ast
import fnmatch
import os
import re

from sampo import core as c

LIB = "plugin/lib/sampo/"
SHIM_TEXT = ('"""Old import path, kept for two releases (T-2742): the module is sampo.{n}."""\n'
             'import sys\nimport sampo.{n}\nsys.modules[__name__] = sys.modules["sampo.{n}"]\n')
READ_CAP = 2_000_000  # a path's text is read to this many bytes at most: a rule about content never needs more

# module-level lists and tables of the repo-shape modules that are not a rule a path can touch, each with its reason
NOT_A_RULE = {
    "test_docs.SKILLS": "the skill names the Skills class checks one by one: a skill is added in its own task, not by a path",
    "test_docs.CATEGORY_SKILLS": "the three category skills the listing test expects",
    "test_docs.USER_ONLY": "which skills are user-invoked only: a property of the skill, not of a path",
    "test_docs.READ_ONLY_TOOLS": "the tool names a read-only agent may hold",
    "test_docs.EDITING_AGENTS": "the extra tools the agents that edit may hold, derived from core.EDITING_AGENTS: an agent's own property",
    "test_docs.HOOK_EVENTS": "the hook events hooks.json must name, fixed by Claude Code",
    "test_docs.OWN_REFERENCES": "the reference files a skill may name, fixed by the skills folder",
    "test_rename_aliases.CALLS": "the call names the old-module scan reads a first argument of: the scan's own vocabulary",
    "test_rename_scan.FM_ONLY_FILES": "the three files whose fm-only regexes are judged by matching: fixed by the test",
    "test_rename_scan.FM_ONLY_OK": "the reviewed fm-only comparisons: each entry names its own line",
    "test_rename_scan.OLD_NS_ALLOWED": "the reviewed old-namespace lines, each with its reason",
    "test_fast_equiv.VOLATILE": "the answer fields two runs may differ in: the comparison's own vocabulary",
    "test_fast_equiv.OS_ADDED": "the environment names an OS adds: the comparison's own vocabulary",
}


def root_dir():
    """The repo the running Sampo's plugin lives in."""
    return os.path.dirname(c.PLUGIN_ROOT)


def _tree(root, module):
    try:
        with open(os.path.join(root, "plugin", "tests", module + ".py"), encoding="utf-8") as f:
            return ast.parse(f.read())
    except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
        return None


def _value(node):
    """A literal's value, a set or tuple of one and a split string of names included; None when it isn't a literal."""
    if isinstance(node, ast.Call):
        f = node.func
        if isinstance(f, ast.Name) and f.id in ("set", "frozenset", "tuple", "list") and len(node.args) == 1:
            v = _value(node.args[0])
            return None if v is None else list(v)
        if isinstance(f, ast.Attribute) and f.attr == "split" and isinstance(f.value, ast.Constant) \
                and isinstance(f.value.value, str) and not node.args:
            return f.value.value.split()
        return None
    try:
        return ast.literal_eval(node)
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return None


def _assigned(tree, name):
    """The value node of the module-level `name = ...`, else None."""
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return n.value
    return None


def _function(tree, name):
    """(its class name or "", the def) of the first function called name anywhere in the module, else None."""
    for n in ast.walk(tree):
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name == name:
                    return n.name, m
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return "", n
    return None


def _class_where(tree, pred):
    """The first class of the module with a function for which pred(function) holds, as (class name, function)."""
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and pred(m):
                    return n.name, m
    return None


def _names(fn):
    return {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(fn) if isinstance(n, ast.Attribute)}


def _strings(fn):
    return [n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def _rule(module, cls, kind, test, requirement, edit, constants=(), **data):
    return {"id": f"{module}.{cls}" if cls else module, "module": module, "class": cls, "kind": kind, "test": test,
            "requirement": requirement, "edit": edit, "constants": [f"{module}.{k}" for k in constants], **data}


# ---------------------------------------------------------------- the extractors (one per kind of rule)

def _pairs(node):
    """The (file.py, function) pairs a table of them holds: tuples of two names, or a set comprehension over a tuple of
    function names for one file."""
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Tuple) and len(n.elts) == 2 and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in n.elts) \
                and n.elts[0].value.endswith(".py"):
            out.append((n.elts[0].value, n.elts[1].value))
        elif isinstance(n, ast.SetComp) and isinstance(n.elt, ast.Tuple) and len(n.elt.elts) == 2 \
                and isinstance(n.elt.elts[0], ast.Constant) and isinstance(n.generators[0].iter, ast.Tuple):
            out += [(n.elt.elts[0].value, e.value) for e in n.generators[0].iter.elts if isinstance(e, ast.Constant)]
    return out


def _origin_sites(root):
    tree = _tree(root, "test_run")
    got = tree and _class_where(tree, lambda f: any(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "sites"
                                                                                   for t in n.targets) for n in ast.walk(f)))
    if not got:
        return None
    cls, fn = got
    sites, listed = {}, {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            if n.targets[0].id == "sites" and isinstance(n.value, ast.Dict):
                for k, v in zip(n.value.keys, n.value.values):
                    if isinstance(k, ast.Tuple) and isinstance(v, ast.Constant) and len(k.elts) == 2 \
                            and all(isinstance(e, ast.Constant) for e in k.elts):
                        sites.setdefault(k.elts[0].value, {})[k.elts[1].value] = v.value
            elif n.targets[0].id == "listed":
                for f, g in _pairs(n.value):
                    listed.setdefault(f, {})[g] = "listed"
    given = _assigned(tree, "LISTED_GIVEN")
    for f, g in (_pairs(given) if given is not None else ()):
        listed.setdefault(f, {})[g] = "listed"
    if not sites:
        return None
    return _rule("test_run", cls, "origin-sites", fn.name,
                 "every function of plugin/lib/sampo that calls run_command passes origin= (the site's own) or is listed with its reason",
                 "the `sites` dict (origin sites) or the `listed` sets in ClosureReuse, plugin/tests/test_run.py",
                 constants=("LISTED_GIVEN",), sites=sites, listed=listed)


def _operator_switches(root):
    try:
        with open(os.path.join(root, "plugin", "tests", "run.py"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
    except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
        return None
    base = _assigned(tree, "OPERATOR_SWITCHES")
    got = _value(base) if base is not None else None
    if got is None:
        return None
    out = set(got)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add" \
                and isinstance(n.func.value, ast.Name) and n.func.value.id == "OPERATOR_SWITCHES" \
                and n.args and isinstance(n.args[0], ast.Constant):
            out.add(n.args[0].value)
    return out


def _env(root):
    tree = _tree(root, "test_run")
    got = tree and _class_where(tree, lambda f: "OPERATOR_SWITCHES" in _names(f))
    harness = _value(_assigned(tree, "HARNESS_ENV")) if tree and _assigned(tree, "HARNESS_ENV") is not None else None
    ops = _operator_switches(root)
    if not got or harness is None or ops is None:
        return None
    cls, fn = got
    pat = next((s for s in _strings(fn) if "FOREMAN" in s and "SAMPO" in s and "(" in s), None)
    subs = next((tuple(e.value for e in n.elts) for n in ast.walk(fn) if isinstance(n, ast.Tuple) and n.elts
                 and all(isinstance(e, ast.Constant) and e.value in ("lib", "hooks", "bin") for e in n.elts)), None)
    if not pat or not subs:
        return None
    return _rule("test_run", cls, "env-switch", fn.name,
                 "every FOREMAN_/SAMPO_ name a file under plugin/lib, hooks or bin reads is an operator switch (a test clears it) "
                 "or a named harness name (a test may inherit it)",
                 "OPERATOR_SWITCHES in plugin/tests/run.py (it changes behaviour under test) or HARNESS_ENV in plugin/tests/test_run.py",
                 constants=("HARNESS_ENV",), pattern=pat, dirs=list(subs), harness=sorted(harness), operator=sorted(ops))


def _shim(root):
    tree = _tree(root, "test_rename_aliases")
    got = tree and _class_where(tree, lambda f: "shims" in _names(f))
    if not got or not _function(tree, "shims") or _assigned(tree, "SHIM") is None:
        return None
    cls, fn = got
    return _rule("test_rename_aliases", cls, "shim", fn.name,
                 "each plugin/lib/sampo module keeps an old import path: plugin/lib/fmNAME.py, exactly the shim text, for two releases",
                 "a new file plugin/lib/fmNAME.py holding the shim text", constants=("SHIM",))


def _master(root):
    tree = _tree(root, "test_docs")
    got = tree and _class_where(tree, lambda f: any("### plugin/lib modules" in s for s in _strings(f)))
    if not got:
        return None
    cls, fn = got
    return _rule("test_docs", cls, "master-bullet", fn.name,
                 "each plugin/lib module has one bullet in MASTER.md's '### plugin/lib modules' (the map's one-Read index, linking its "
                 "docs/map shard line)",
                 "a `- `fmNAME` (...)` bullet in MASTER.md and its full line in the docs/map/files-lib-N.md shard")


def _map_size(root):
    tree = _tree(root, "test_docs")

    def size_of(f):
        return next((n.args[1].value for n in ast.walk(f) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "assertLessEqual"
                     and len(n.args) >= 2 and isinstance(n.args[1], ast.Constant) and isinstance(n.args[1].value, int)), None)

    def line_of(f):
        return next((n.comparators[0].value for n in ast.walk(f) if isinstance(n, ast.Compare) and isinstance(n.ops[0], ast.Gt)
                     and isinstance(n.comparators[0], ast.Constant) and isinstance(n.comparators[0].value, int)), None)

    got = tree and _class_where(tree, lambda f: size_of(f) is not None and line_of(f) is not None)
    if not got:
        return None
    cls, fn = got
    size, line = size_of(fn), line_of(fn)
    return _rule("test_docs", cls, "map-size", fn.name,
                 f"MASTER.md and each docs/map shard fit one Read: at most {size} bytes and no line over {line} characters",
                 "split the shard (a new docs/map/files-lib-N.md, linked from MASTER.md) or shorten the line", size=size, line=line)


def _left_out(root):
    tree = _tree(root, "test_left_out")
    got = _function(tree, "silent_sites") if tree else None
    user = tree and (_class_where(tree, lambda f: "silent_sites" in _names(f) and "silent" in f.name)
                     or _class_where(tree, lambda f: "silent_sites" in _names(f)))
    if not got or not user:
        return None
    pat = next((s for s in _strings(got[1]) if "join" in s and "[:" in s), None)
    near = next((tuple(e.value for e in n.elts) for n in ast.walk(got[1]) if isinstance(n, ast.Tuple) and len(n.elts) > 1
                 and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in n.elts) and "more(" in {e.value for e in n.elts}), None)
    skip = next((s for s in _strings(got[1]) if s.startswith("# not a list")), None)
    if not pat or not near or not skip:
        return None
    return _rule("test_left_out", user[0], "silent-cut", user[1].name,
                 "a list cut at N (join(...[:N])) says how many it left out: 'more(', 'left out' or 'len(' on its line, the one before or "
                 "the two after, or `# not a list: <why>` on it",
                 "use c.more / c.joinmore at the cut, or the `# not a list: <why>` comment", pattern=pat, near=list(near), skip=skip)


def _fast(root):
    tree = _tree(root, "test_fast_equiv")
    got = _class_where(tree, lambda f: f.name == "test_mirrored_python_is_unchanged") if tree else None
    watched = _value(_assigned(tree, "WATCHED")) if tree and _assigned(tree, "WATCHED") is not None else None
    mirrored = _value(_assigned(tree, "MIRRORED")) if tree and _assigned(tree, "MIRRORED") is not None else None
    if not got or not watched or not mirrored:
        return None
    return _rule("test_fast_equiv", got[0], "fast-mirror", got[1].name,
                 "sampo-fast mirrors the guard hook's Python: a change to a watched file makes the fast hook defer to Python until it is "
                 "rebuilt, a change to a mirrored function fails the hash test until main.rs is checked against it",
                 "re-check plugin/native/crates/sampo-fast/src/main.rs, then set its MIRRORS to the hashes the test prints",
                 constants=("WATCHED", "MIRRORED"), watched=list(watched), mirrored=list(mirrored))


def _surfaces(root):
    tree = _tree(root, "test_rename_scan")
    got = _class_where(tree, lambda f: "leftover" in _names(f)) if tree else None
    surf = _value(_assigned(tree, "SURFACES")) if tree and _assigned(tree, "SURFACES") is not None else None
    base = _value(_assigned(tree, "BASELINE")) if tree and _assigned(tree, "BASELINE") is not None else None
    if not got or not surf or base is None:
        return None
    return _rule("test_rename_scan", got[0], "rename-surface", got[1].name,
                 f"a file on a surface adds no line that names the old product name outside the kept forms: the count is held at {base} and only goes down",
                 "say Sampo; a form kept on purpose goes in KEPT in plugin/tests/test_rename_scan.py", constants=("SURFACES",),
                 surfaces=list(surf), baseline=base)


def _spelling(root):
    tree = _tree(root, "test_rename_scan")
    got = _class_where(tree, lambda f: "fm_spellings" in _names(f)) if tree else None
    teach = _value(_assigned(tree, "TEACH_SURFACES")) if tree and _assigned(tree, "TEACH_SURFACES") is not None else None
    pat = _value(_assigned(tree, "FM_SPELLING")) if tree and _assigned(tree, "FM_SPELLING") is not None else None
    if not got or not teach or not pat:
        return None
    return _rule("test_rename_scan", got[0], "fm-spelling", got[1].name,
                 "a teaching surface (docs, skills, commands, agents, rules) teaches `sampo VERB`, never `fm VERB`",
                 "write `sampo` for the command", constants=("TEACH_SURFACES",), surfaces=list(teach), pattern=pat)


RULES = (_origin_sites, _env, _shim, _master, _map_size, _left_out, _fast, _surfaces, _spelling)


def index(root=None):
    """The rules the repo-shape tests hold, as records: id (module.Class), kind, test (the method), requirement, edit and the
    kind's own data. A kind whose test module no longer has its shape is not in the list (see unindexed)."""
    root = root or root_dir()
    return [r for r in (ex(root) for ex in RULES) if r]


# ---------------------------------------------------------------- the completeness check

def structured_constants(tree):
    """The module-level ALL-CAPS names bound to a table of names (a tuple, list, set, dict or a split string of them)."""
    out = []
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id.isupper():
            v = n.value
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id in ("set", "frozenset", "tuple", "list") and v.args:
                v = v.args[0]
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "split" and isinstance(v.func.value, ast.Constant):
                out.append(n.targets[0].id)
            elif isinstance(v, (ast.Tuple, ast.List, ast.Set, ast.Dict, ast.DictComp, ast.SetComp, ast.ListComp)) \
                    and any(isinstance(m, ast.Constant) and isinstance(m.value, str) for m in ast.walk(v)):
                out.append(n.targets[0].id)
    return out


def unindexed(root=None):
    """What a repo-shape module holds that has no index entry, each as one line: a core.REPO_SHAPE entry no rule is read from,
    an extractor whose test shape is gone, a table of names no rule claims and NOT_A_RULE does not excuse, and a NOT_A_RULE
    entry for a table that is gone."""
    root = root or root_dir()
    rules = index(root)
    out = []
    for ex in RULES:
        if ex(root) is None:
            out.append(f"{ex.__name__.lstrip('_')}: its test no longer has the shape this index reads (plugin/lib/sampo/rules.py {ex.__name__})")
    for name in c.REPO_SHAPE:
        mod, _, cls = name.partition(".")
        if not any(r["module"] == mod and (not cls or r["class"] == cls) for r in rules):
            out.append(f"{name}: a repo-shape test with no rule in the index (add an extractor in plugin/lib/sampo/rules.py)")
    claimed = {k for r in rules for k in r["constants"]}
    seen = set()
    for mod in c.repo_shape_modules():
        tree = _tree(root, mod)
        for name in (structured_constants(tree) if tree else ()):
            key = f"{mod}.{name}"
            seen.add(key)
            if key not in claimed and key not in NOT_A_RULE:
                out.append(f"{key}: a table of names in a repo-shape test that no rule claims (claim it in an extractor, or give its "
                           "reason in NOT_A_RULE in plugin/lib/sampo/rules.py)")
    out += [f"{k}: listed in NOT_A_RULE but the table is gone" for k in sorted(set(NOT_A_RULE) - seen)]
    return out


# ---------------------------------------------------------------- a path against the index

def _glob(pat):
    """A surface glob as a regex: ** crosses folders, * does not."""
    return re.compile("".join(".*" if m == "**" else "[^/]*" if m == "*" else re.escape(m) for m in re.split(r"(\*\*|\*)", pat)) + r"\Z")


def _text(root, rel, text):
    if text is not None:
        return text
    full = os.path.realpath(os.path.join(root, rel))
    if os.path.commonpath([os.path.realpath(root), full]) != os.path.realpath(root):
        return None  # outside the repo (an absolute or .. path): the rules are the repo's, nothing there is read
    try:
        with open(full, "rb") as f:
            return f.read(READ_CAP).decode("utf-8", "replace")
    except OSError:
        return None


def _module_name(rel):
    """NAME for plugin/lib/sampo/NAME.py, else None."""
    if rel.startswith(LIB) and rel.endswith(".py") and "/" not in rel[len(LIB):]:
        name = rel[len(LIB):-3]
        return name if name.isidentifier() and not name.startswith("_") else None
    return None


def _touch_origin(rule, rel, text, root):
    name = os.path.basename(rel)
    if not rel.startswith(LIB) or not rel.endswith(".py"):
        return None
    entries = {**rule["sites"].get(name, {}), **rule["listed"].get(name, {})}
    calls = bool(text and re.search(r"\brun_command\(", text))
    if not entries and not calls:
        return None
    note = (f"{len(entries)} function(s) named: " + ", ".join(f"{f} ({o})" for f, o in sorted(entries.items()))) if entries else \
        "calls run_command and is not named: pass origin= and add the function to `sites`, or list it with its reason"
    return {"owed": calls and not entries, "note": note, "sites": dict(sorted(entries.items()))}


def _touch_env(rule, rel, text, root):
    parts = rel.split("/")
    if text is None or len(parts) < 3 or parts[0] != "plugin" or parts[1] not in rule["dirs"]:
        return None
    names = sorted(set(re.findall(rule["pattern"], text)))
    if not names:
        return None
    new = [n for n in names if n not in rule["operator"] and n not in rule["harness"]]
    return {"owed": bool(new), "literals": names, "unclassified": new,
            "note": (f"unclassified: {', '.join(new)}" if new else f"{len(names)} name(s), all classified")}


def _touch_shim(rule, rel, text, root):
    name = _module_name(rel)
    if not name:
        return None
    shim = f"plugin/lib/fm{name}.py"
    got = _text(root, shim, None)
    want = SHIM_TEXT.format(n=name)
    return {"owed": got != want, "shim": shim, "note": f"{shim} " + ("is the shim" if got == want else
            "is missing" if got is None else "is not exactly the shim text")}


def _touch_master(rule, rel, text, root):
    name = _module_name(rel)
    if not name:
        return None
    master = _text(root, "MASTER.md", None) or ""
    sect = master.split("\n### plugin/lib modules\n", 1)[1].split("\n#", 1)[0] if "\n### plugin/lib modules\n" in master else ""
    bullet = f"- `fm{name}`" in sect
    shard = None
    for dp, _, fs in os.walk(os.path.join(root, "docs", "map")):
        for f in sorted(fs):
            if f.startswith("files-lib") and f"\n- `fm{name}`" in (_text(root, os.path.join("docs", "map", f), None) or ""):
                shard = f
    owed = []
    if not bullet:
        owed.append("MASTER.md has no bullet")
    if not shard:
        owed.append("no docs/map/files-lib-N.md line")
    return {"owed": bool(owed), "master_bullet": bullet, "shard": shard,
            "note": f"`fm{name}`: " + ("; ".join(owed) if owed else f"bullet in MASTER.md, line in docs/map/{shard}")}


def _touch_size(rule, rel, text, root):
    if rel != "MASTER.md" and not re.fullmatch(r"docs/map/[\w.-]+\.md", rel):
        return None
    if text is None:
        return None
    size = len(text.encode("utf-8"))
    long_ = [i for i, ln in enumerate(text.splitlines(), 1) if len(ln) > rule["line"]]
    return {"owed": size > rule["size"] or bool(long_), "bytes": size, "limit": rule["size"], "long_lines": long_[:5],
            "note": f"{size} of {rule['size']} bytes" + (f"; lines over {rule['line']} characters: {long_[:5]}" if long_ else "")}


def _touch_cut(rule, rel, text, root):
    if text is None or not rel.startswith("plugin/lib/") or not rel.endswith(".py"):
        return None
    lines = text.split("\n")
    bad, cuts = [], 0
    for i, ln in enumerate(lines):
        if re.search(rule["pattern"], ln) and rule["skip"] not in ln:
            cuts += 1
            if not any(k in " ".join(lines[max(0, i - 1):i + 3]) for k in rule["near"]):
                bad.append(f"{i + 1}: {ln.strip()[:100]}")
    if not cuts:
        return None
    more = f"; {len(bad) - 10} left out" if len(bad) > 10 else ""
    return {"owed": bool(bad), "cuts": cuts, "silent": bad[:10],
            "note": f"{cuts} cut list(s), {len(bad)} silent" + "".join(f"\n      {b}" for b in bad[:10]) + more}


def _touch_fast(rule, rel, text, root):
    rel_plugin = rel[len("plugin/"):] if rel.startswith("plugin/") else None
    if rel_plugin not in rule["watched"]:
        return None
    mod = os.path.basename(rel)[:-3] if rel.endswith(".py") else ""
    fns = [m for m in rule["mirrored"] if m.partition(".")[0] == mod]
    return {"owed": False, "mirrored": fns,
            "note": "watched by sampo-fast" + (f"; mirrored: {', '.join(fns)}" if fns else (", and mirrored whole" if rel_plugin == "hooks/hook" else ""))}


def _touch_surface(rule, rel, text, root):
    hit = next((s for s in rule["surfaces"] if _glob(s).match(rel)), None)
    if not hit:
        return None
    if rule["kind"] == "fm-spelling":
        n = len(re.findall(rule["pattern"], text)) if text else 0
        return {"owed": n > 0, "surface": hit, "spellings": n, "note": f"surface {hit}: {n} `fm VERB` spelling(s)"}
    return {"owed": False, "surface": hit, "baseline": rule["baseline"], "note": f"surface {hit} (baseline {rule['baseline']} lines)"}


TOUCH = {"origin-sites": _touch_origin, "env-switch": _touch_env, "shim": _touch_shim, "master-bullet": _touch_master,
         "map-size": _touch_size, "silent-cut": _touch_cut, "fast-mirror": _touch_fast, "rename-surface": _touch_surface,
         "fm-spelling": _touch_surface}


def rel_path(path, root):
    """PATH as the repo-relative, slash-separated name the rules are written against (lexical: a path outside the repo stays as given)."""
    p = os.path.normpath(path if os.path.isabs(path) else os.path.join(root, path))
    r = os.path.relpath(p, root)
    return os.path.normpath(path).replace(os.sep, "/") if r.startswith("..") else r.replace(os.sep, "/")


def touches(path, root=None, rules=None, text=None):
    """The rules `path` touches, each as {id, kind, test, requirement, edit, owed, note, ...the kind's detail}. `text` stands in
    for the file's content (a path that is not there yet, or a change not written)."""
    root = root or root_dir()
    rel = rel_path(path, root)
    body = _text(root, rel, text)
    out = []
    for r in (index(root) if rules is None else rules):
        got = TOUCH[r["kind"]](r, rel, body, root)
        if got:
            out.append({"id": r["id"], "kind": r["kind"], "test": r["test"], "requirement": r["requirement"], "edit": r["edit"], **got})
    return out


def report(paths, root=None):
    """{path: [rule, ...]} for each path, the index read once."""
    root = root or root_dir()
    rules = index(root)
    return {p: touches(p, root, rules) for p in paths}


def render(data):
    """The text `sampo rules` prints."""
    lines = []
    for path, hits in data.items():
        lines.append(f"{path}: " + (f"{len(hits)} rule(s)" if hits else "touches no shape rule"))
        for h in hits:
            lines.append(f"  {h['id']} [{h['kind']}] {'OWED' if h['owed'] else 'ok'}: {h['note']}")
            lines.append(f"    requires: {h['requirement']}")
            lines.append(f"    edit: {h['edit']}")
    return "\n".join(lines)


def cmd_rules(args):
    """`sampo rules PATH...`: per path, the repo-shape rules it touches (test class, requirement, what to edit); --json the same."""
    from sampo import cli
    if not args.paths:
        raise cli.UsageError("sampo rules needs a path (sampo rules plugin/lib/sampo/NAME.py)")
    root = root_dir()
    rules = index(root)
    data = {p: touches(os.path.abspath(p), root, rules) for p in args.paths}
    cli.out(args, data, render(data))
