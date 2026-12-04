"""T-5033 (a slice of T-4333): every write that lands in the repo goes through core.redact_local, or is on a reviewed list.

The private-term list (T-3529) is only worth something if no path that puts text into the repository skips it. The reader
tripwire (test_private_terms, T-4804) classifies who READS the list; this one inventories the WRITE sites: an AST walk over
every file under plugin/lib finds each place a file is written (core.write_atomic, open(..., 'w'), Path.write_text, a
copy, sync's _write) and asks two things of it:
  * is its target bound for the repo (the project root, the worktree of a draft, the .sampo mirror, CHANGELOG, docs)? A
    sink whose content is already redacted with redact_local counts as bound too: the code meant it to travel.
  * if so, is the text it writes routed through redact_local: directly, through a name assigned from it, or through a
    function of the same module that calls it (sync._outgoing), the way the known sites do (sync.py, repeats.py,
    profile.py, draft.py; release.py wraps a name it shows, not a file)?
A repo-bound write that is neither goes on REVIEWED_UNROUTED (file, function) with the reason it is safe, or is fixed. A
new sink therefore fails the build, and an entry nothing needs any more fails it too (the list never grows a ghost).
The walk is static and flow-insensitive on purpose: it follows import aliases, `x = c.write_atomic`, and local names
assigned from an expression (three hops), not a call that reaches a sink through another module's argument."""
import ast
import os
import re
import unittest

from helpers import LIB, ForemanTestCase, read_text

from sampo import core as c

SINK_FUNCS = {"write_atomic": 1, "_write": 1}  # callee name -> index of the argument holding the text written
WRITE_METHODS = {"write_text", "write_bytes"}  # Path(x).write_text(text): the target is the receiver
COPY_FUNCS = {"copy", "copy2", "copyfile", "copytree", "move", "replace", "rename"}  # (src, dst): text goes unredacted
REPO_NAMES = {"root", "repo_root", "mirror", "MIRROR"}  # a path that starts at the project's root or its .sampo mirror
REPO_ATTRS = {"root", "MIRROR"}  # p.root, c.MIRROR
REPO_WORDS = ("CHANGELOG", "README", ".sampo", "docs/")  # a literal in the path
# Not counted as repo-bound by themselves: a scratch folder (tempfile, a lane's or a bench's worktree) and a move of a file
# the repo already holds; a sink that redacts with redact_local is counted wherever it writes.
LENIENT = ("redact_display", "private_terms_lenient")  # the display reading: never what the repo gets (T-4817)

# (file, function) of a repo-bound write whose text is NOT passed through redact_local, each with why that is safe. A write
# that carries user, task or machine text does not belong here: route it (strict, so an unreadable list refuses) first.
_SCRATCH = "writes a scratch copy, a bench or exam workdir or a drill's fake repo: no file of the project's own repo"
_STATE = "writes under the project's state folder (p.dir, the louhi/exam root), which is git-ignored and never synced"
_EDIT = ("edits the project's own source at the user's command, from text the repo already held or the user gave: not "
         "machine or task text")
_STAMP = "a lock, stamp, cache or sidecar of fixed or numeric content: no text from the user, a task or the machine"
_MSG_ID = "a commit message of fixed words and a task id or version number: no text from a person, a task or the machine"
REVIEWED_UNROUTED = {
    # T-5033: reviewed one by one (the write's text and folder read at the sink)
    ("bench.py", "run_case"): "a bench case's CLAUDE.md is Foreman's own rules template (fixed text) in the bench's throwaway "
                              "worktree, never the project's",
    ("core.py", "_keep_scratch_out_of_git"): "appends the fixed SCRATCH_EXCLUDES lines to the git exclude file: no task or "
                                             "machine text",
    ("core.py", "write_scratch"): "a plan draft or brief copy under .fm-scratch (T-7662: written through the folder's fd), which "
                                  "_keep_scratch_out_of_git excludes from git: scratch, never committed",
    ("core.py", "move_into_scratch"): "moves an answered andon note the repo already holds into .fm-scratch (T-7662: through the "
                                      "folder's fd), which _keep_scratch_out_of_git excludes from git: no new text",
    ("landlock.py", "_keep_anchor"): "the lane's anchor file under Sampo's state folder (core.state_dir), not the repo",
    ("landlock.py", "_record"): "the lane's in-flight record under Sampo's state folder (core.state_dir), not the repo",
    ("lanepilot.py", "_commit_fix"): _MSG_ID + " (the round number and the task id)",
    ("redfirst.py", "_put"): _SCRATCH + " (a copy of the module tree under a mkdtemp root, deleted after the run)",
    ("redfirst.py", "_run"): _SCRATCH + " (the same mkdtemp tree as _put; only the diff it returns is used)",
    ("smithbench.py", "seed_claude_meta"): _STATE + " (a bench's fake Sampo home under its own fhome)",
    ("draft.py", "ahead"): _MSG_ID + " (the draft's commit)",
    ("draft.py", "cmd_draft"): _MSG_ID + " (the draft's commit)",
    ("lanes.py", "resume"): _MSG_ID + " (the WIP commit of a stopped builder)",
    ("custompanels.py", "_edit"): _EDIT + " (one panels defs file of the project, read and rewritten under a lock)",
    ("louhi.py", "_lanes_drill"): _SCRATCH + " (a drill's fake repo commits)",
    ("louhi.py", "do"): _SCRATCH + " (a drill's fake repo commits)",
    ("louhi.py", "gate_mutations"): _SCRATCH + " (a mutation run's scratch repo commits)",
    ("release.py", "_commit"): _MSG_ID + " (Foreman VERSION)",
    ("release.py", "_push"): _MSG_ID + " (the release merge commit's message, Foreman VERSION; the tag's is in tag())",
    ("release.py", "commit"): _MSG_ID + " (Release VERSION)",
    ("rune.py", "publish"): _MSG_ID + " (a fixed genesis line)",
    ("callcards.py", "_apply"): _EDIT + " (a calling card's patch, restored from the copy it kept)",
    ("callcards.py", "run_tests"): "writes a test file into the card's own scratch tree, byte for byte as the card gave it",
    ("change.py", "cmd_rewrite"): _EDIT + " (fm rewrite)",
    ("change.py", "cmd_spec"): "fm spec: the user's own wish (plain, cut to 200) as the docstring of the test file they asked "
                               "for, a source file they read and commit, never a machine or task field",
    ("claims.py", "renew"): _STAMP,
    ("cli.py", "cmd_sensitive"): "the project's Claude settings: only permissions.defaultMode changes, no text from anyone",
    ("cli.py", "_git_exclude"): "adds fixed ignore patterns to .git/info/exclude, a file git never commits",
    ("cli.py", "task_prove"): _SCRATCH + " (fm task prove copies the files into a worktree it checks)",
    ("cli.py", "task_prove_hunks"): _SCRATCH + " (the worktree of a hunk check)",
    ("core.py", "check_claim"): _STAMP + " (a flock file's descriptor)",
    ("panelmotion.py", "frame"): "returns the played svg as text to its caller and writes no file: its `_write` is the svg "
                                 "serializer appending to a list",
    ("panels.py", "sheet"): "writes the grid svg of a spec that readme.private_hits checked before the draw (refused on a "
                            "private term, home path or private address), so the labels hold none; the svg markup is not "
                            "passed through redact_local, which could rewrite its numbers",
    ("smith.py", "put_back"): "puts the file's own saved copy back where it was (the bytes watch kept): a restore with no new "
                              "text, and redact_local would change the bytes it must keep",
    ("core.py", "lane_cargo_config"): "a fixed cargo config (the lane's target folder) that is written only when git ignores it",
    ("doctor.py", "repair"): "moves a damaged file into the quarantine folder: a rename, no text is rewritten",
    ("drill.py", "__init__"): _SCRATCH,
    ("edit.py", "cmd_edit"): _EDIT + " (fm edit)",
    ("fastbuild.py", "_make_root"): _SCRATCH + " (fixed sample files for the fast-build bench)",
    ("fastbuild.py", "build_fast"): _STAMP + " (the fast build's lock)",
    ("headroom.py", "_save"): "a cache file of measured token counts, in the state folder's cache path",
    ("headroom.py", "ask"): "the model's answers to a ranked set, cached in the state folder's asked file (_asked_path under "
                            "state_dir), never a repo file",
    ("cardauthor.py", "_try"): "stages a card draft under the state folder and renames it into the state store (authored_dir); "
                               "the repo-name hit is the gate's root argument, followed flow-insensitively",
    ("smith.py", "search_apply"): "applies a candidate's edits to its own throwaway copy of the tree, never the project's files",
    ("lanes.py", "auto_prune"): _STAMP + " (the prune stamp)",
    ("long.py", "gen"): _SCRATCH + " (a long-run bench's key file)",
    ("louhi.py", "_lean_grew"): _STATE,
    ("louhi.py", "_write"): _SCRATCH + " (the exam repos louhi renders)",
    ("louhi.py", "freeze_set"): _STATE,
    ("louhi.py", "gen"): _STATE,
    ("louhi.py", "one"): _SCRATCH,
    ("mint.py", "_scenario"): _SCRATCH,
    ("mint.py", "gen"): _STATE,
    ("mission.py", "compose"): "the mission and its pack go to the state folder's research/ (git-ignored), each redacted with "
                               "c.redact for the terminal it is also printed to",
    ("movemod.py", "_apply"): _EDIT + " (fm move: a module's text moves and its imports change)",
    ("movemod.py", "_rollback"): _EDIT + " (puts the original text back)",
    ("outcomes.py", "reverts"): "a cache of git-log answers (hashes, times, task ids) in the state folder",
    ("playbooks.py", "ratchet"): "playbook sizes in tokens, a number per bundled playbook: no text",
    ("prove.py", "_keep"): _STATE + " (prove-tests/)",
    ("prove.py", "_recheck"): _SCRATCH + " (a test written into a copy of the repo)",
    ("prove.py", "_written"): _SCRATCH + " (a test written into a copy of the repo)",
    ("py.py", "heal"): "restores a crash-emptied tracked file from HEAD's own blob, byte for byte",
    ("readme.py", "diagram"): "an SVG from a spec that readme.private_hits scanned first (strict: an unreadable list raises "
                              "before the write); the text is the spec's labels, not task or machine text",
    ("release.py", "_changelog"): "moves the file's own '## Unreleased' notes under a new version heading: no new text",
    ("release.py", "bump"): "rewrites a version number in the manifest: a version string, no text",
    ("release.py", "changelog"): "adds a version heading and today's date to the CHANGELOG: no user or task text",
    ("research.py", "cached_fetch"): "a cache of a fetched public page, in the state folder",
    ("rune.py", "_author_project"): _STATE,
    ("rune.py", "exam"): _STATE + " (the genesis exam's draft per scenario, under louhi.root)",
    ("selfgate.py", "_tree"): _SCRATCH + " (the self-gate's copy of the tree at a commit)",
    ("shape.py", "draft"): "writes a stub copied from a sibling file the repo already holds, with 'x' (never over a file)",
    ("smith.py", "_hold_tree"): _STAMP + " (a lock file)",
    ("smith.py", "_leave_out_built"): "appends fixed ignore patterns for build output to .git/info/exclude",
    ("smith.py", "_proof_before"): _SCRATCH + " (the tree as it was before the change, for the proof)",
    ("smith.py", "harness_revert"): _EDIT + " (puts the file's own bytes back)",
    ("smith.py", "keep_own"): _SCRATCH + " (the smith's own copy of the tree)",
    ("smith.py", "proof_run"): _SCRATCH,
    ("smithbench.py", "_write"): _SCRATCH,
    ("smithmod.py", "cmd_codemod"): _EDIT + " (fm codemod)",
    ("sync.py", "export"): "the mirror's fixed README, a fixed .gitattributes line and the fleet file of drift hashes: "
                           "constants and hashes, no text of a task or a person (everything else it writes goes through "
                           "_outgoing)",
    ("sync.py", "import_"): "pulls the mirror's text INTO the local state folder: the direction is inward, and the text was "
                            "redacted when it was exported",
    ("sync.py", "move"): "renames the mirror folder and retitles its fixed README: no new text",
    ("tidy.py", "_check_memory"): "removes duplicate lines from the user's own memory index, in the state folder, after "
                                  "archiving a copy",
    ("tidy.py", "_prune_exam_work"): _STAMP + " (a prune date)",
    ("watch.py", "_git_kept"): "a cache of git-log answers (hashes, times, task ids) in the state folder",
}


_WALKED = {}  # tree -> (every node, {child: parent}, {function: the calls inside it, nested functions' too})


def _walked(tree):
    """One ast.walk per tree for the whole run: the walks of 178 modules dominate the time otherwise."""
    got = _WALKED.get(tree)
    if got is None:
        nodes = list(ast.walk(tree))
        parents = {ch: n for n in nodes for ch in ast.iter_child_nodes(n)}
        calls = {n: [] for n in nodes if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for n in nodes:
            if isinstance(n, ast.Call):
                up = parents.get(n)
                while up is not None:
                    if up in calls:
                        calls[up].append(n)
                    up = parents.get(up)
        got = _WALKED[tree] = (nodes, parents, calls)
    return got


def _alias_map(tree):
    """{local name: the name it stands for}: `from m import write_atomic as wa`, and `wa = c.write_atomic`."""
    nodes = _walked(tree)[0]
    alias = {a.asname: a.name for n in nodes if isinstance(n, ast.ImportFrom) for a in n.names if a.asname}
    for n in nodes:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            v = n.value
            if isinstance(v, ast.Attribute):
                alias[n.targets[0].id] = v.attr
            elif isinstance(v, ast.Name):
                alias[n.targets[0].id] = alias.get(v.id, v.id)
    return alias


def _callee(call, alias):
    fn = call.func
    if isinstance(fn, ast.Attribute):
        return fn.attr
    return alias.get(fn.id, fn.id) if isinstance(fn, ast.Name) else ""


def _functions(tree):
    return list(_walked(tree)[2])


_ASSIGNS = {}  # function node -> {name: [expressions]}: keyed by the node itself, which keeps it alive (an id could be reused)


def _assigned(func, name):
    """Every expression the function assigns to `name` (flow-insensitive): =, :=, +=, annotated, `with … as`."""
    table = _ASSIGNS.get(func)
    if table is None:
        table = _ASSIGNS[func] = {}
        for n in ast.walk(func):
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    for m in ast.walk(t):  # a, b = x and x[k] = y: every name bound on the left reads from the right
                        if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store):
                            table.setdefault(m.id, []).append(n.value)
            elif isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)):
                for m in ast.walk(n.target):
                    if isinstance(m, ast.Name):
                        table.setdefault(m.id, []).append(n.iter)
            elif isinstance(n, (ast.AugAssign, ast.AnnAssign)) and isinstance(n.target, ast.Name) and n.value is not None:
                table.setdefault(n.target.id, []).append(n.value)
            elif isinstance(n, ast.NamedExpr):
                table.setdefault(n.target.id, []).append(n.value)
            elif isinstance(n, ast.With):
                for i in n.items:
                    if isinstance(i.optional_vars, ast.Name):
                        table.setdefault(i.optional_vars.id, []).append(i.context_expr)
    return table.get(name, [])


def _nodes(expr, func, hops=3, through_attr=True):
    """expr's nodes, and those of the expressions its local names were assigned from (`hops` deep). through_attr False:
    a name only used as `p.dir` is not followed (p = Project(root) says nothing about where p.dir is)."""
    seen, todo, out = set(), [(expr, hops)], []
    while todo:
        e, left = todo.pop()
        based = set() if through_attr else {id(a.value) for a in ast.walk(e) if isinstance(a, ast.Attribute)}
        for n in ast.walk(e):
            out.append(n)
            if isinstance(n, ast.Name) and left and func is not None and id(n) not in based and (n.id, left) not in seen:
                seen.add((n.id, left))
                todo += [(v, left - 1) for v in _assigned(func, n.id)]
    return out


def _routers(trees):
    """{(file, function)} that call redact_local (its alias too) and never the lenient reading: what a write may call to
    have its text routed (sync._outgoing, profile.scrub)."""
    out = set()
    for f, tree in trees.items():
        if f == "core.py":
            continue
        alias = _alias_map(tree)
        for fn, inside in _walked(tree)[2].items():
            calls = [_callee(n, alias) for n in inside]
            if "redact_local" in calls and not set(calls) & set(LENIENT):
                out.add((f, fn.name))
    return out


def _routed(nodes, f, alias, routers):
    for n in nodes:
        if not isinstance(n, ast.Call):
            continue
        name = _callee(n, alias)
        if name == "redact_local" or (f, name) in routers:
            return True
        if isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) \
                and (n.func.value.id + ".py", n.func.attr) in routers:  # profile.scrub(...)
            return True
    return False


def _repo_bound(nodes):
    for n in nodes:
        if isinstance(n, ast.Name) and n.id in REPO_NAMES or isinstance(n, ast.Attribute) and n.attr in REPO_ATTRS:
            return True
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and any(w in n.value for w in REPO_WORDS):
            return True
    return False


STATE_ATTRS = {"dir", "state"}  # p.dir: the state folder
STATE_CALLS = {"state_dir", "mkdtemp", "gettempdir", "mkstemp", "TemporaryDirectory", "NamedTemporaryFile", "home",
               "expanduser", "scratch",
               # T-5033 ratchet: state helpers that only ever return a state, home or install-manifest path. base() is
               # cardauthor's callcards folder under state_dir(); foreman_home() is Foreman's machine home (slug aliases);
               # paths() is setup's install paths, whose written keys (settings, CLAUDE.md, manifest) sit under home or state
               "base", "foreman_home", "paths",
               # T-8475: cpu's one state file, <state_dir>/cpu.json (_state_path; cpu's writes all go through it).
               # Only the qualified cpu name: a bare `_state` also matches lanepilot's unrelated _state(main, b)
               "_state_path"}
# T-10249: the systemd user unit folder and the watcher's unit path, both under home (the writes of run_service_on,
# service_on and start). Keyed by the file that defines them (file: names), never by a bare name: a unit_dir() or
# _service_path() call anywhere else is not exempt. sentinel reaches the folder as sv.unit_dir (dotted).
STATE_HELPERS = {"serve.py": {"unit_dir"}, "sentinel.py": {"_service_path", "sv.unit_dir"}}
STATE_NAMES = {"tmp", "tmpdir", "tmp_dir", "scratch", "state", "state_dir", "folder_state", "TMP", "STATE", "wt", "lane",
               "state_path"}  # headroom._write: its callers pass only the state folder's cache and asked files


def _provably_local(nodes, local_fns=(), state=()):
    """A target the walk can show is under the state folder, a temp folder or home (never the repo's tree): a path built
    from p.dir, state_dir(), tempfile, or a name that says so. Anything else is treated as maybe-the-repo (review: the
    REPO_NAMES list alone misses an unlisted variable or a helper-built path). local_fns: the helpers of the same file
    whose every return is provably local (see _local_helpers). state: STATE_HELPERS of that file, matched as written (a
    bare name, or a dotted module.name), never by the attribute name alone."""
    for n in nodes:
        if isinstance(n, ast.Attribute) and n.attr in STATE_ATTRS:
            return True
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            dotted = f"{f.value.id}.{name}" if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else name
            if name in STATE_CALLS | set(local_fns) or dotted in local_fns or dotted in state:
                return True
        if isinstance(n, ast.Name) and n.id in STATE_NAMES:
            return True
    return False


def _local_return(expr, func, hops=3, state=()):
    """A returned expression is local when it is built from a state path (as before), or when it is a name none of whose
    assignments in the function is a non-local expression (flow-insensitive, `hops` deep: `d = os.path.join(p.dir, …);
    return d`). A name with no assignment in the function (a parameter) is not local. state: the file's STATE_HELPERS."""
    if _provably_local(list(ast.walk(expr)), state=state):
        return True
    if isinstance(expr, ast.Name) and hops:
        # A parameter is never local, even when the function reassigns it (`p = os.path.join(p.dir, x)`): its value is the caller's.
        params = {a.arg for a in [*func.args.posonlyargs, *func.args.args, *func.args.kwonlyargs]}
        params |= {a.arg for a in (func.args.vararg, func.args.kwarg) if a is not None}
        if expr.id in params:
            return False
        vals = _assigned(func, expr.id)
        return bool(vals) and all(_local_return(v, func, hops - 1, state) for v in vals)
    return False


def _local_helpers(tree, state=()):
    """T-5033: the functions of one file whose every return is provably local, so a call to one (_path(p) returning
    os.path.join(p.dir, …)) is a state path. A helper with any return the walk cannot place is not one: it stays unplaced.
    One level: a helper that returns another helper's path is not followed."""
    out = set()
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            rets = [r.value for r in ast.walk(fn) if isinstance(r, ast.Return) and r.value is not None]
            if rets and all(_local_return(r, fn, state=state) for r in rets):
                out.add(fn.name)
    return out


def _commit_message(call, name):
    """git commit -m / -qm / -am / merge -m: the message argument (a commit lands in the repo's history)."""
    words = [a.value for a in call.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
    if not ({"commit", "merge"} & set(words)):
        return []
    out = []
    for i, a in enumerate(call.args[:-1]):
        if isinstance(a, ast.Constant) and isinstance(a.value, str) and re.fullmatch(r"-[a-zA-Z]*m", a.value):
            out.append(call.args[i + 1])
    return [a for a in out if not isinstance(a, ast.Constant)]  # a fixed message carries no text from anywhere


def _write_mode(call):
    mode = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "mode"), None)
    if mode is None:
        return False
    return not isinstance(mode, ast.Constant) or not isinstance(mode.value, str) or bool(set(mode.value) & set("wax+"))


def _is_os(call):
    return isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and call.func.value.id == "os"


def _os_write_flags(call):
    """os.open(path, flags): a write when the flags name WRONLY, RDWR, CREAT, APPEND or TRUNC."""
    flags = ast.unparse(call.args[1]) if len(call.args) > 1 else ""
    return any(w in flags for w in ("WRONLY", "RDWR", "CREAT", "APPEND", "TRUNC"))


def _written_in(call, func, parents):
    """What an open(...) write puts in the file: the arguments of every .write(...) / json.dump(...) inside its `with`
    (the whole function when it is not in one)."""
    scope = parents.get(call)
    while scope is not None and not isinstance(scope, (ast.With, ast.FunctionDef, ast.AsyncFunctionDef)):
        scope = parents.get(scope)
    scope = scope if isinstance(scope, ast.With) else func
    out = []
    for n in ast.walk(scope) if scope is not None else []:
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("write", "writelines", "dump"):
            out += n.args[:1]
    return out


def sink_findings(trees, strict=False):
    """trees {file: ast}. Returns (every write site as (file, function, line, bound for the repo, routed), the
    (file, function) set of the repo-bound ones that are not routed through redact_local)."""
    routers, sinks = _routers(trees), []
    for f, tree in sorted(trees.items()):
        alias = _alias_map(tree)
        nodes, parents, _ = _walked(tree)
        state = STATE_HELPERS.get(f, set())  # T-10249: this file's own unit-folder helpers, by file
        local_fns = _local_helpers(tree, state)

        def enclosing(node):
            while node in parents and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                node = parents[node]
            return node if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else None

        for n in nodes:
            if not isinstance(n, ast.Call):
                continue
            name, fn = _callee(n, alias), enclosing(n)
            if name in SINK_FUNCS and (len(n.args) > 1 or n.keywords or any(isinstance(a, ast.Starred) for a in n.args)):
                # review: a text passed by keyword or unpacked is still the text; with the shape unknown, every argument
                # is both the target and the content
                plain = [a for a in n.args if not isinstance(a, ast.Starred)]
                if len(plain) == len(n.args) and len(n.args) > SINK_FUNCS[name]:
                    target, content = [n.args[0]], [n.args[SINK_FUNCS[name]]] + [k.value for k in n.keywords]
                else:
                    every = list(n.args) + [k.value for k in n.keywords]
                    target, content = every, every
            elif _commit_message(n, name):
                target, content = [], _commit_message(n, name)
            elif name in WRITE_METHODS and isinstance(n.func, ast.Attribute):
                target, content = [n.func.value], n.args[:1]
            elif name == "open" and n.args and (_write_mode(n) if not _is_os(n) else _os_write_flags(n)):
                target, content = [n.args[0]], _written_in(n, fn, parents)
            elif name in COPY_FUNCS and len(n.args) > 1 and isinstance(n.func, ast.Attribute) \
                    and isinstance(n.func.value, ast.Name) and n.func.value.id in ("shutil", "os"):
                target, content = [n.args[1]], []  # a copy has no text to redact: never routed
            else:
                continue
            body = [m for e in content for m in _nodes(e, fn)]
            routed = bool(content) and _routed(body, f, alias, routers)
            # a commit message (no target) is always the repo's; strict: a target not provably local counts as bound too
            bound = routed or not target or any(
                _repo_bound(_nodes(t, fn, through_attr=False))
                or strict and not _provably_local(_nodes(t, fn, through_attr=False), local_fns, state) for t in target)
            sinks.append((f, fn.name if fn is not None else "", n.lineno, bound, routed))
    return sinks, {(f, fn) for f, fn, _, bound, routed in sinks if bound and not routed}


_PARSED = {}


def parse_lib():
    """Every module of plugin/lib (the top level and plugin/lib/sampo), parsed once per process (the tree objects key the
    _ASSIGNS cache). T-5033: the walk covers plugin/lib as the task names it, not only the sampo package."""
    if not _PARSED:
        lib = os.path.join(LIB, "sampo")
        _PARSED.update({f: ast.parse(read_text(os.path.join(lib, f))) for f in sorted(os.listdir(lib)) if f.endswith(".py")})
        _PARSED.update({f: ast.parse(read_text(os.path.join(LIB, f))) for f in sorted(os.listdir(LIB)) if f.endswith(".py")})
    return _PARSED


# the sites the task names (sync.py ~269 and ~375, repeats.py ~274 and ~305, draft.py ~170): the walk must see each as a
# routed write, and each router it names as one, or it has stopped looking. release.py ~545 wraps a name it shows (a router,
# not a file it writes); profile.py ~140 is the scrub its callers write through.
KNOWN_ROUTED = {("sync.py", "export"), ("repeats.py", "file"), ("repeats.py", "draft"), ("draft.py", "ahead")}
KNOWN_ROUTERS = {("sync.py", "_outgoing"), ("profile.py", "scrub"), ("release.py", "shown")}


UNCLASSIFIED_MAX = 228  # T-9978: 228 after merging trunk (the merged trunk work adds one write the walk cannot place); 227 once moonscale's store folder is spelt from p.dir (its grow, store and misses writes
# are placed), cli's _write_pid takes the project (p.dir) and serve's unit_dir is a home path (STATE_CALLS). Was 236 (T-9287):
# 236 once custompanels' _edit and cmd_board are routed and panelmotion.frame, panels.sheet and
# smith.put_back are reviewed (REVIEWED_UNROUTED); a helper returns a local path only when every return is one (_local_return).
# T-8795: 240 once cpu's state writes (_state, _state_path, _save_app: the state folder) are placed
# and custompanels' _edit and cmd_board are reviewed. Was 242 (T-7903: still 242 after wardhead's exports and readme's shots.json were routed through redact_local by
# value and fleet's three writers placed; the unplaced ones now include lanes' _pm_revert, _restore_andon, levelcache.put.
# The cap is kept, not raised. Was 242 (T-5033):
# measured 238 over the sampo package, then 242 once the walk also covers plugin/lib's top level:
# fmguard's four cache/index writers (_index_store, _index_failed, _index_spawn, _cache_store) take their folder as a
# parameter, so the walk cannot place them; none is repo-bound (the routing test does not list them). Was 317.


class PrivateSinkInventory(unittest.TestCase):
    def test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed(self):
        sinks, unrouted = sink_findings(parse_lib())
        self.assertEqual(sorted(unrouted - set(REVIEWED_UNROUTED)), [],
                         "a write bound for the repo that skips c.redact_local: wrap its text (strict: c.redact_local("
                         "c.redact(text))), or review it into REVIEWED_UNROUTED (file, function) with the reason")
        self.assertEqual(sorted(set(REVIEWED_UNROUTED) - unrouted), [],
                         "reviewed as unrouted, but it is routed now (or gone): drop it from REVIEWED_UNROUTED")
        self.assertEqual([k for k, why in REVIEWED_UNROUTED.items() if len(why) < 20], [], "say why each is safe")
        # the walk still sees what it knew (one test: each full walk of plugin/lib is seconds of CPU)
        routed = {(f, fn) for f, fn, _, _, r in sinks if r}
        self.assertEqual(sorted(KNOWN_ROUTED - routed), [], "the walk no longer finds a routed write it knew")
        self.assertEqual(sorted(KNOWN_ROUTERS - _routers(parse_lib())), [], "the walk no longer finds a router it knew")
        self.assertGreater(len(sinks), 200, "the walk found almost no write sites: it is not looking")

    def test_a_synthetic_unwrapped_sink_is_caught(self):
        wrapped = ("from sampo import core as c\n\ndef good(p, body):\n    c.write_atomic(os.path.join(p.root, 'a.md'), "
                   "c.redact_local(c.redact(body)))\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(wrapped)})[1], set())
        for why, src in {
            "write_atomic to the root": "def bad(p, body):\n    c.write_atomic(os.path.join(p.root, 'a.md'), body)\n",
            "an open() write to the CHANGELOG": "def bad(root, body):\n    with open(os.path.join(root, 'CHANGELOG.md'), 'a') as f:\n"
                                                "        f.write(body)\n",
            "a name assigned from the root": "def bad(p, body):\n    dest = os.path.join(p.root, 'docs', 'x.md')\n"
                                             "    path = dest\n    c.write_atomic(path, body)\n",
            "an aliased write_atomic": "from sampo.core import write_atomic as wa\n\ndef bad(p, body):\n    wa(p.root + '/x', body)\n",
            "write_text": "def bad(p, body):\n    Path(p.root, 'x.md').write_text(body)\n",
            "a copy into the mirror": "def bad(src, mirror):\n    shutil.copy(src, os.path.join(mirror, 'x.md'))\n",
            "a text redacted only for display": "def bad(p, body):\n    c.write_atomic(os.path.join(p.root, 'x.md'), "
                                                "c.redact_display(body))\n",
            "a helper that only displays": "def shown(t):\n    return c.redact_display(t)\n\ndef bad(p, body):\n"
                                           "    c.write_atomic(os.path.join(p.root, 'x'), shown(body))\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], {("x.py", "bad")}, why)

    def test_a_wrap_on_a_different_value_does_not_hide_an_unwrapped_sink(self):  # review finding: flow-insensitive routing
        for why, src in {
            "a wrap on another variable": "def bad(p, body, other):\n    safe = c.redact_local(other)\n"
                                          "    c.write_atomic(os.path.join(p.root, 'x'), body)\n",
            "a wrap on another variable, a second write": "def bad(p, a, b):\n"
                                                          "    c.write_atomic(os.path.join(p.root, 'x'), c.redact_local(a))\n"
                                                          "    c.write_atomic(os.path.join(p.root, 'y'), b)\n",
            "a keyword text": "def bad(p, body):\n    c.write_atomic(os.path.join(p.root, 'x'), text=body)\n",
            "a starred text": "def bad(p, args):\n    c.write_atomic(*args)\n"
                              "    c.write_atomic(os.path.join(p.root, 'x'), *args)\n",
            "a keyword path and text": "def bad(p, body):\n    c.write_atomic(path=os.path.join(p.root, 'x'), text=body)\n",
            "a commit message": "def bad(p, body):\n    _git(p.root, 'commit', '-qm', body)\n",
            "a commit message, split flag": "def bad(p, body):\n    _git(p.root, 'commit', '-m', body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], {("x.py", "bad")}, why)
        for why, src in {
            "a wrapped keyword text": "def ok(p, body):\n    c.write_atomic(os.path.join(p.root, 'x'), text=c.redact_local(body))\n",
            "a wrapped commit message": "def ok(p, body):\n    _git(p.root, 'commit', '-qm', c.redact_local(body))\n",
            "a state path": "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'x'), body)\n",
            "a fixed commit message": "def ok(p):\n    _git(p.root, 'commit', '-qm', 'init')\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], set(), why)

    def test_strict_mode_flags_a_target_it_cannot_show_is_local(self):
        for why, src in {
            "a path from an unlisted name": "def bad(checkout, body):\n    c.write_atomic(os.path.join(checkout, 'x'), body)\n",
            "a path built by a helper": "def bad(p, body):\n    c.write_atomic(_where(p, 'x'), body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)}, strict=True)[1], {("x.py", "bad")}, why)
        ok = "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'x'), body)\n"
        self.assertEqual(sink_findings({"x.py": ast.parse(ok)}, strict=True)[1], set())

    def test_a_helper_whose_every_return_is_local_places_its_callers_only(self):
        # T-5033: fleet._path(p) returns os.path.join(p.dir, …): its callers' writes are state writes. A helper with any
        # return the walk cannot place (another root, a variable) keeps its callers unplaced.
        local = ("def _path(p):\n    return os.path.join(p.dir, 'fleet.json')\n\n"
                 "def ok(p, body):\n    c.write_atomic(_path(p), body)\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(local)}, strict=True)[1], set())
        mixed = ("def _path(p, branch):\n    if branch:\n        return os.path.join(p.dir, 'a')\n"
                 "    return os.path.join(p.root, 'a')\n\n"
                 "def bad(p, body, branch):\n    c.write_atomic(_path(p, branch), body)\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(mixed)}, strict=True)[1], {("x.py", "bad")})
        # A parameter the helper reassigns from a local path is still the caller's value: the helper is not local.
        reassigned = ("def _path(p, name):\n    p = os.path.join(p.dir, name)\n    return p\n\n"
                      "def bad(p, body):\n    c.write_atomic(_path(p, 'x'), body)\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(reassigned)}, strict=True)[1], {("x.py", "bad")})

    def test_the_target_the_walk_cannot_place_does_not_grow(self):
        """The inversion the heuristic lacks: every write whose target is not provably under the state folder, a temp
        folder or home. REVIEWED_UNROUTED lists the repo-bound ones by reason; these are the unclassified rest, kept as a
        ratchet (lower the number when one is routed or placed; a new one must be a state path or be routed)."""
        strict = sink_findings(parse_lib(), strict=True)[1] - set(REVIEWED_UNROUTED)
        self.assertLessEqual(len(strict), UNCLASSIFIED_MAX, "a new write whose target the walk cannot place: build its "
                             "path from p.dir / c.state_dir(), or route its text through c.redact_local")

    def test_a_unit_folder_helper_is_state_only_in_the_file_that_defines_it(self):  # T-10249: keyed by file, not bare name
        unit = "def bad(p, body):\n    c.write_atomic(os.path.join({call}, 'x'), body)\n"
        for f, call in (("serve.py", "unit_dir()"), ("sentinel.py", "sv.unit_dir()"), ("sentinel.py", "_service_path(p)")):
            with self.subTest(file=f, call=call):
                self.assertEqual(sink_findings({f: ast.parse(unit.format(call=call))}, strict=True)[1], set())
        for f, call in (("cpu.py", "unit_dir()"), ("night.py", "serve.unit_dir()"), ("cpu.py", "_service_path(p)"),
                        ("serve.py", "sv.unit_dir()")):
            with self.subTest(file=f, call=call):
                self.assertEqual(sink_findings({f: ast.parse(unit.format(call=call))}, strict=True)[1], {(f, "bad")})

    def test_the_walk_follows_a_wrap_through_an_alias_a_name_and_a_helper(self):
        for why, src in {
            "an aliased redact_local": "from sampo.core import redact_local as rl\n\ndef ok(p, body):\n"
                                       "    c.write_atomic(os.path.join(p.root, 'x'), rl(body))\n",
            "a name assigned from it": "def ok(p, body):\n    clean = c.redact_local(c.redact(body))\n    out = '# t\\n' + clean\n"
                                       "    c.write_atomic(os.path.join(p.root, 'x'), out)\n",
            "a helper of the file": "def _out(t):\n    return c.redact_local(c.redact(t))\n\ndef ok(p, body):\n"
                                    "    c.write_atomic(os.path.join(p.root, 'x'), _out(body))\n",
            "a write in a with": "def ok(root, body):\n    with open(os.path.join(root, 'CHANGELOG.md'), 'w') as f:\n"
                                 "        f.write(c.redact_local(body))\n",
            "a path outside the repo": "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'x'), body)\n",
            "a read": "def ok(root):\n    with open(os.path.join(root, 'CHANGELOG.md')) as f:\n        return f.read()\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], set(), why)
        other = {"profile.py": ast.parse("def scrub(t):\n    return c.redact_local(t)\n"),
                 "y.py": ast.parse("def ok(p, body):\n    c.write_atomic(os.path.join(p.root, 'x'), profile.scrub(body))\n")}
        self.assertEqual(sink_findings(other)[1], set(), "another module's router, named as module.function")


class UnroutedSinksTheWalkFound(ForemanTestCase):
    """The three repo-bound writes the first walk found carrying user or task text with only c.redact (secrets), never the
    machine's layout or the private terms: AGENTS.md (fm export), the lessons' rule files (fm recall --export-rules) and the
    CHANGELOG line of a close. Each now reads /home/<name> as ~ (redact_local), and an unreadable list writes nothing."""

    HOME = "/home/wombat/proj"  # a made-up name: the layout redact_local hides is any /home/<name>

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def damage(self):
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "wb") as f:
            f.write(b'["wombat')  # not JSON: the list exists and cannot be read

    def lesson(self, text, files):
        self.fm("task", "new", "Lesson", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        tid = c.load_briefs(self.p)[-1].id
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", "--lesson", text)
        b = next(x for x in c.load_briefs(self.p, include_archive=True) if x.id == tid)
        b.set_section("Files touched", "".join(f"- {f}\n" for f in files))
        c.save_brief(self.p, b)
        return tid

    def test_fm_export_writes_the_home_folder_as_a_tilde_and_refuses_on_an_unreadable_list(self):
        self.fm("fix", "add", f"boom in {self.HOME}/run.sh", "--do", f"rerun {self.HOME}/run.sh")
        target = os.path.join(self.repo, "AGENTS.md")
        self.damage()
        done = self.fm("export", "agents", check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(os.path.exists(target), "an unreadable list: nothing written")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        self.fm("export", "agents")
        text = read_text(target)
        self.assertIn("rerun ~/proj/run.sh", text)
        self.assertNotIn("wombat", text)

    def test_the_lessons_rule_files_write_the_home_folder_as_a_tilde_and_refuse_on_an_unreadable_list(self):
        tid = self.lesson(f"run {self.HOME}/run.sh from its folder", ["src/run.sh"])
        folder = os.path.join(self.repo, ".claude", "rules", "foreman-lessons")
        self.damage()
        self.assertNotEqual(self.fm("recall", "--export-rules", check=False).returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(folder, f"{tid}.md")), "an unreadable list: nothing written")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        self.fm("recall", "--export-rules")
        text = read_text(os.path.join(folder, f"{tid}.md"))
        self.assertIn("run ~/proj/run.sh from its folder", text)
        self.assertNotIn("wombat", text)

    def test_a_retire_with_an_unreadable_list_refuses_before_it_changes_anything(self):
        from sampo import recall
        tid = self.lesson("keep it short", ["src/run.sh"])
        self.fm("recall", "--export-rules")
        self.damage()
        before = dict(recall.retired_lessons(self.p))
        done = self.fm("recall", "--lessons", "--retire", f"{tid}.1", "--why", "no longer helps", check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(recall.retired_lessons(self.p), before, "refused before the retirement was recorded")

    def test_an_export_with_nothing_to_write_does_not_need_the_list(self):
        self.damage()
        self.fm("recall", "--export-rules")  # no lesson with files: nothing lands in the repo, so nothing to refuse

    def test_a_close_s_changelog_line_writes_the_home_folder_as_a_tilde_and_refuses_on_an_unreadable_list(self):
        from types import SimpleNamespace

        from sampo import cli
        path = os.path.join(self.repo, "CHANGELOG.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Changelog\n\n## Unreleased\n\n- older (T-1000).\n")
        task = SimpleNamespace(id="T-9001")
        fields = {"changelog": f"fm no longer fails in {self.HOME}/run.sh (T-9001)."}
        self.damage()
        cli._changelog_line(self.p, task, fields)  # the task is done by now: reported, not raised (a half-closed task)
        self.assertNotIn("T-9001", read_text(path), "an unreadable list: nothing written")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        cli._changelog_line(self.p, task, fields)
        text = read_text(path)
        self.assertIn("fm no longer fails in ~/proj/run.sh (T-9001).", text)
        self.assertNotIn("wombat", text)


if __name__ == "__main__":
    unittest.main()
