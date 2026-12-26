"""fm map / fm impact (T-0044): a small map of the project for grounding — its gates, layout, entry points, the
files that change most, and which tests go with which source files (by name) — kept in the project's state dir and
rebuilt only when HEAD moves. Stdlib and git only; run by fm commands, never by a hook."""
import collections
import functools
import json
import os
import re
import shlex

from sampo import core as c
from sampo.base.text import CLOSERS, OPENERS
from sampo.core import subprocess  # T-3577: imported on first use

_TEST = c.TESTISH  # T-0295: one test-file pattern
_ENTRY = c.lazy(r"(^|/)(__main__\.py|main\.\w+|cli\.\w+|app\.\w+|index\.\w+|manage\.py|bin/[^/]+)$")
_CODE = c.CODE
HOT = 8
OUT_MAX = 1500


_git = functools.partial(c._git, timeout=30)  # T-0961: fmcore's runner, stdout or ""


def _name_stem(path):
    base = os.path.basename(path).split(".")[0]
    return re.sub(r"^test_|_test$", "", base)


def _family(test, sources, ext, *, stems=None):
    """T-4448: a test named for a family (test_smith_cards) guards the module that heads it (smith.py), so a change to
    smith.py runs every test_smith_* module. Name equality and suffix only linked test_smith.py: a land's affected gate
    passed a smith.py merge while test_smith_cards was red."""
    stem = _name_stem(test)
    return [s for s in sources if s.endswith(ext) and len(name := stems[s] if stems is not None else _name_stem(s)) >= 4
            and stem.startswith(name + "_")]


def _pytest_importable(root=None):
    """T-8613, T-12398: whether the python3 the gate runs can import pytest, so the gate `python3 -m pytest` would run:
    probed under the project's environment (its .venv first), not this process's."""
    return not c._no_pytest(env=c._probe_env(root))


def _nested(files, name):
    """T-6010: the tracked manifests named `name` below the root, shallowest first, at most 8, none in a vendored, dependency
    or fixture folder: a repo whose root has no manifest of a kind still has its gates in its subfolders."""
    skip = {"vendor", "node_modules", "third_party", "fixtures", "fixture", "testdata"}
    got = [f for f in files if f.rsplit("/", 1)[-1] == name and "/" in f and not skip & set(f.split("/")[:-1])]
    return sorted(got, key=lambda f: (f.count("/"), f))[:8]


def _head_text(root, rel):
    """The first 200,000 characters of a manifest, '' when it can't be read."""
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
            return f.read(200_000)
    except OSError:
        return ""


def _scripts(root, rel):
    """The gate scripts a package.json names, in the order they run."""
    try:
        with open(os.path.join(root, rel)) as f:
            scripts = json.load(f).get("scripts") or {}
        return [k for k in ("test", "lint", "typecheck", "build") if k in scripts]
    except (OSError, ValueError, AttributeError, TypeError, RecursionError):
        return []


def _targets(root, rel):
    """The gate targets a Makefile names."""
    return list(dict.fromkeys(re.findall(r"(?m)^(test|lint|check)\s*:", _head_text(root, rel))))


def _gates(root, files, checks):
    found = list(checks)
    names = set(files)
    runner = min((f for f in files if re.search(r"(^|/)(tests?/run(_tests)?|run_?tests)\.py$", f)), key=len, default=None)
    if runner:  # T-0987: the repo's own runner knows its import paths; unittest discover may not
        found.append(f"python3 {runner}")
    tests = [f for f in files if re.search(r"(^|/)(test_\w*|\w*_test)\.py$", f)]
    def mentions_pytest(name):
        try:
            with open(os.path.join(root, name), encoding="utf-8", errors="replace") as f:
                return "pytest" in f.read(200_000)
        except OSError:
            return False
    pytest = names & {"pytest.ini", "conftest.py", "tox.ini"} or any(f.endswith("/conftest.py") for f in files) \
        or any(n in names and mentions_pytest(n) for n in ("pyproject.toml", "setup.cfg", "requirements-dev.txt"))
    # T-8613: pytest is the gate only when the repo names no runner of its own and pytest is installed to run it
    runs_pytest = bool(pytest) and not runner and _pytest_importable(root)  # T-12398: and the project's python3 can import it
    if runs_pytest:
        found.append("python3 -m pytest -q")  # T-0850: a command that runs, not "pytest (or unittest)"
    # T-6010: a subfolder's own manifest counts too, for what the root's does not run: a script or target the root names is
    # taken to cover the whole repo; a crate outside a workspace and a nested Go module are never run by the root's command
    mine = _scripts(root, "package.json") if "package.json" in names else []
    found += [f"npm run {k}" for k in mine]
    for f in _nested(files, "package.json"):
        found += [f"npm --prefix {shlex.quote(os.path.dirname(f))} run {k}" for k in _scripts(root, f) if k not in mine]
    alone = True
    if "Cargo.toml" in names:
        text = _head_text(root, "Cargo.toml")
        workspace = bool(re.search(r"(?m)^\s*\[workspace[\].]", text))
        found.append("cargo test --workspace" if workspace and re.search(r"(?m)^\s*\[package\]", text) else "cargo test")
        alone = bool(text) and not workspace  # a root manifest that can't be read is taken to cover its folders
    found += [f"cargo test --manifest-path {shlex.quote(f)}" for f in (_nested(files, "Cargo.toml") if alone else [])]
    if "go.mod" in names:
        found.append("go test ./...")
    found += [f"go -C {shlex.quote(os.path.dirname(f))} test ./..." for f in _nested(files, "go.mod")]
    mine = _targets(root, "Makefile") if "Makefile" in names else []
    found += [f"make {t}" for t in mine]
    for f in _nested(files, "Makefile"):
        found += [f"make -C {shlex.quote(os.path.dirname(f))} {t}" for t in _targets(root, f) if t not in mine]
    if tests and not runs_pytest and not any("test" in g for g in found):  # T-0850: only when nothing else runs them
        found.append("python3 -m unittest discover -s tests -q" if all(f.startswith("tests/") for f in tests)
                     else "python3 -m unittest discover -q")
    return list(dict.fromkeys(found))


def _test_links(root, files, tracked):
    """Both the complete map and a close use this exact name, family, folder and marker join."""
    sources = [f for f in files if _CODE.search(f) and not _TEST.search(f)]
    # One index per build. Recomputing these inside both joins took millions of regex calls per checkout.
    stems = {s: _name_stem(s) for s in sources}
    tops = {f.split("/", 1)[0] for f in files if "/" in f}
    mix = collections.defaultdict(collections.Counter)  # T-2267: code vs not, per second-level folder (plugin/skills)
    for f in files:
        if f.count("/") >= 2:
            mix["/".join(f.split("/")[:2])][bool(_CODE.search(f))] += 1  # not a list: a path or word fragment, not a list
    prose = {d for d, n in mix.items() if n[False] > n[True]}
    links = {}
    for t in (f for f in files if _TEST.search(f) and _CODE.search(f)):
        stem, ext = _name_stem(t), os.path.splitext(t)[1]
        if owners := rust_owners(t):  # T-15131: its place names its module; its name says nothing (tests.rs, contests.rs)
            srcs = [s for s in owners if s in stems]
        else:
            # same language; the source's name is the test's, or ends with it (test_guard.py → fmguard.py)
            # T-0709: a short name links when only a short prefix comes before it (test_bus.py → fmbus.py)
            srcs = [s for s, name in stems.items() if s.endswith(ext) and name.endswith(stem)
                    and (len(stem) >= 4 or len(name) - len(stem) <= 2)]
            srcs += [s for s in _family(t, sources, ext, stems=stems) if s not in srcs]  # T-4448: test_smith_cards → smith.py
        if ext == ".rs" and (manifest := _cargo_manifest(t, tracked)):
            # A common target name in two packages does not link their sources.
            srcs = [s for s in srcs if _cargo_manifest(s, tracked) == manifest]
        srcs += _folders(root, t, tops, prose)
        srcs += [s for s in _marked(root, t) if s in tracked and s not in srcs]
        if srcs:
            links[t] = srcs
    return links


def _candidate_path(root, rel):
    """Discovery reads tracked, repository-relative files only, without symlink components."""
    if any(part in ("", ".", "..") for part in rel.split("/")):
        return ""
    path = os.path.join(os.path.realpath(root), rel)
    return path if os.path.realpath(path) == path else ""


def _candidate_text(root, rel, limit, *, header=False):
    try:
        with c.open_regular(_candidate_path(root, rel)) as f:
            raw = f.read(limit + 1)
        if b"\0" in raw or (not header and len(raw) > limit):
            return ""
        return raw[:limit].decode("utf-8", errors="replace" if header else "strict")
    except (OSError, ValueError):
        return ""


def _cargo_manifest(path, tracked, root=None):
    """The closest package boundary, including a nested crate under another package's src/."""
    parts = path.split("/")
    for i in reversed(range(len(parts))):
        manifest = "/".join([*parts[:i], "Cargo.toml"])
        if manifest in tracked or root and os.path.lexists(os.path.join(root, manifest)):
            return manifest
    return None


def cargo_integrations(root, paths):
    """T-14772: {test: (manifest, package name, sources)} for ordinary integration targets.
    Keep these proof candidates out of tests_for, which also grants editing scope."""
    sources = [f for f in paths if f.endswith(".rs") and not _TEST.search(f) and "src/" in f]
    if not sources:
        return {}
    import tomllib
    listed = c.git_paths(_git(root, "ls-files", "-z", fail=None))
    if listed is None:  # which integration targets exist decides what is selected: refuse rather than select none
        raise ChangeReadError("git could not list the tracked files: the cargo targets can't be selected. Retry.")
    tracked = set(listed)
    by_manifest = collections.defaultdict(set)
    for path in sources:
        if os.path.isfile(_candidate_path(root, path)):
            manifest = _cargo_manifest(path, tracked, root)
            if manifest in tracked and path.startswith(manifest[:-len("Cargo.toml")] + "src/"):
                by_manifest[manifest].add(path)
    targets, tests = {}, collections.defaultdict(list)
    for test in tracked.union(paths):
        if match := re.fullmatch(r"(.*?/)?tests/(\w[\w-]*)\.rs", test, re.ASCII):
            tests[(match[1] or "") + "Cargo.toml"].append((test, match[2]))
    for manifest, sources in by_manifest.items():
        try:
            data = tomllib.loads(_candidate_text(root, manifest, 256 << 10))
        except (ValueError, RecursionError):
            continue
        package, custom = data.get("package"), data.get("test", [])
        if not isinstance(package, dict) or package.get("autotests", True) is not True or not isinstance(custom, list):
            continue
        name = package.get("name")
        if not isinstance(name, str) or not re.fullmatch(r"\w[\w-]*", name, re.ASCII):
            continue
        for test, target in tests[manifest]:
            # An explicit target can name another file or replace the standard harness.
            if any(not isinstance(t, dict) or not isinstance(t.get("name"), str) or t["name"] == target for t in custom):
                continue
            if os.path.isfile(_candidate_path(root, test)):
                targets[test] = (manifest, name, sources)
    return targets


_RUST_TOKEN = c.lazy(r"""//[^\n]*|/\*|[bc]?r(#*)"|"(?:[^"\\]|\\[\s\S])*"|'(?:[^'\\]|\\.)'|\w+|\S""")


def _rust_tokens(text):
    """Ignore comments, including nested blocks. Quoted examples never supply attributes or braces."""
    tokens, pos = [], 0
    block = re.compile(r"/\*|\*/")
    while match := _RUST_TOKEN.search(text, pos):
        word, pos = match[0], match.end()
        if word.startswith("//"):
            continue
        if word == "/*":
            depth = 1
            for delimiter in block.finditer(text, pos):
                depth += 1 if delimiter[0] == "/*" else -1
                if not depth:
                    pos = delimiter.end()
                    break
            else:
                return []
            continue
        if match[1] is not None:  # Rust raw strings terminate with the exact number of opening hashes.
            end = '"' + match[1]
            close = text.find(end, pos)
            if close < 0:
                return []
            pos = close + len(end)
        if word == '"':  # unterminated ordinary string
            return []
        tokens.append(word)
    return tokens


def rust_owners(path):
    """T-15131: the sources whose `mod tests;` a Rust tests file can be, [] for any other file: src/tests.rs belongs to the
    crate root or the module of its folder, src/lock/tests.rs also to src/lock.rs. [] too inside a tests folder, whose
    files were read as tests before."""
    folder = os.path.dirname(path)
    if not re.search(c.RUST_TESTS, path) or _TEST.search(folder + "/"):
        return []
    return [os.path.join(folder, name) for name in ("lib.rs", "main.rs", "mod.rs")] + ([folder + ".rs"] if folder else [])


def rust_module_tests(root, path):
    """T-15131: whether a tests.rs is a module, which Cargo runs inside its crate and never by its file name. Only
    PACKAGE/tests/tests.rs is a target of its own (`cargo test --test tests`)."""
    if not re.search(c.RUST_TESTS, path):
        return False
    folder, name = os.path.split(os.path.dirname(path))
    return name != "tests" or not os.path.isfile(os.path.join(root, folder, "Cargo.toml"))


def _rust_tests_file(root, path, text):
    """The tests.rs that the source at path declares with a top-level `#[cfg(test)] mod tests;`, '' for none."""
    if not all(word in text for word in ("cfg", "tests")):
        return ""
    depth = start = 0
    tokens = _rust_tokens(text)
    for i, word in enumerate(tokens):
        depth += (word in OPENERS) - (word in CLOSERS)
        if word == ";" and not depth and re.fullmatch(
                r"# \[ cfg \( test \) \] (?:pub (?:\( \w+ \) )?)?mod tests", " ".join(tokens[start:i])):
            folder, name = os.path.split(path)
            found = os.path.join(folder, "" if name in ("lib.rs", "main.rs", "mod.rs") else name[:-3], "tests.rs")
            return found if os.path.isfile(_candidate_path(root, found)) else ""
        if not depth and (word in (";", "}") or word == "]" and tokens[start:start + 2] == ["#", "!"]):
            start = i + 1  # a leading #![...] speaks of the whole file, not of the item after it
    return ""


def rust_test_section(root, path):
    """The text of a Rust source's own tests, '' when _rust_tests can name none there: from its #[cfg(test)] on, or the
    tests.rs its `#[cfg(test)] mod tests;` declares, put inside that module as the compiler reads it (T-15131)."""
    text = _candidate_text(root, path, 256 << 10)
    if _rust_tests(text):
        start = re.search(r"(?m)^[ \t]*" + c.RUST_CFG_TEST, text)
        return text[start.start():] if start else ""
    tests = _rust_tests_file(root, path, text)
    body = "#[cfg(test)]\nmod tests {\n" + _candidate_text(root, tests, 1 << 20) + "\n}\n" if tests else ""
    return body if _rust_tests(body) else ""


_RUST_TEST_FN = c.lazy(c.RUST_TEST + r" (?:async )?fn ([A-Za-z_]\w*) \( \)", re.A)


def _rust_tests(text):
    """T-14744: ordinary #[test] and #[tokio::test] functions in a top-level #[cfg(test)] mod tests { ... }.
    Labels are local to the file. The runner must confirm a qualified outcome before proof."""
    if not all(word in text for word in ("cfg", "tests", "fn")):
        return []
    tokens = _rust_tokens(text)
    labels, stack, start, module = [], [], 0, False
    pairs = {"(": ")", "[": "]", "{": "}"}
    for i, word in enumerate(tokens):
        if word == "{" and not stack:
            module = tokens[start:i] == ["#", "[", "cfg", "(", "test", ")", "]", "mod", "tests"]
        elif word == "{" and module and stack == ["}"]:
            if match := _RUST_TEST_FN.fullmatch(" ".join(tokens[start:i])):
                labels.append("tests::" + match[1])
        if word in pairs:
            stack.append(pairs[word])
        elif word in CLOSERS and (not stack or stack.pop() != word):
            return []
        if len(stack) <= 1 and (word in (";", "{", "}") or word == "]" and tokens[start:start + 2] == ["#", "!"]):
            start = i + 1
    return [] if stack else list(dict.fromkeys(labels))


_HTML_SOURCE = c.lazy(
    r"\A\ufeff?\s*(?:<!doctype\s+html\s*>\s*)?<!--\s*@?generated\s+(?:by|from)\s+"
    r"""(?:"([\w./ +\-]+)"|'([\w./ +\-]+)'|([\w./+\-]+?))(?:[.;,]?\s+do not edit\.?)?\s*-->""", re.I)


def _html_source(text):
    """Only a leading notice, never a basename guess or a reference in the body."""
    match = _HTML_SOURCE.match(text)
    return next(x for x in match.groups() if x) if match else ""


def _generated_links(root, pages, tracked, base="HEAD"):
    """An edit cannot introduce its own link. Require the same source before and after the edit."""
    links = {}
    for page in pages:
        source = _html_source(_candidate_text(root, page, 4096, header=True))
        if (source and source in tracked and not _TEST.search(source)
                and (_CODE.search(source) or source.endswith((".mjs", ".cjs")))
                and os.path.isfile(_candidate_path(root, source))):
            links[page] = source
    if not links:
        return {}
    from sampo import cli
    # A range may include the commit that introduced the notice. Check its base too.
    for rev in dict.fromkeys(("HEAD", base)):
        tree = c.full_sha(_git(root, "rev-parse", "--verify", "--end-of-options", rev + "^{tree}").strip())
        if not tree:
            return {}
        entries = []
        names = sorted(links)
        for i in range(0, len(names), 64):
            rows = _git(root, "--literal-pathspecs", "ls-tree", "-lz", tree, "--", *names[i:i + 64])
            for row in rows.split("\0"):
                meta, _, page = row.partition("\t")
                parts = meta.split()
                if (page in links and len(parts) == 4 and parts[0] in ("100644", "100755")
                        and parts[1] == "blob" and parts[3].isdigit() and int(parts[3]) <= 4 << 20):
                    entries.append((page, parts[2]))
        pinned = {}
        # Cap batch memory. Oversize or unreadable pages provide no evidence.
        for i in range(0, len(entries), 4):
            batch = entries[i:i + 4]
            blobs = cli._blobs(root, [oid for _, oid in batch])
            for (page, _), text in zip(batch, blobs):
                if text and _html_source(text[:4096]) == links[page]:
                    pinned[page] = links[page]
        links = pinned
        if not links:
            break
    return links


def _discovery(root, files, tracked):
    inline = {f: names for f in files if f.endswith(".rs") and not _TEST.search(f)
              and (names := _rust_tests(_candidate_text(root, f, 256 << 10)))}
    generated = _generated_links(root, (f for f in files if f.lower().endswith((".html", ".htm"))), tracked)
    return {"inline_tests": inline, "generated_from": generated}


def _exact_tests(m, related):
    return {test for test, paths in m["tests"].items() if related.intersection(paths)}


def generated_tests(root, m, changed, base="HEAD"):
    """T-14744: cross one generation notice for selection only. Recheck headers even on a map hit
    because editing a page can change its generator without moving HEAD."""
    pages = {f for f in changed if f.lower().endswith((".html", ".htm"))}
    if "generated_from" in m:
        pages.update(page for page, src in m["generated_from"].items() if src in changed)
    elif changed:  # optional discovery dropped for size: only a page linked directly to a test could add one
        pages.update(f for paths in m["tests"].values() for f in paths if f.lower().endswith((".html", ".htm")))
    if not pages or not m["tests"]:
        return set()
    listed = c.git_paths(_git(root, "ls-files", "-z", fail=None))
    if listed is None:  # the generated links decide which tests run: refuse rather than select none
        raise ChangeReadError("git could not list the tracked files: the generated tests can't be selected. Retry.")
    tracked = set(listed)
    related = set()
    for page, source in _generated_links(root, pages & tracked, tracked, base).items():
        if page in changed:
            related.add(source)
        if source in changed:
            related.add(page)
    # A changed endpoint already has its own direct (possibly hub-limited) selection.
    return {t for t in _exact_tests(m, related - changed) if t in tracked and _TEST.search(os.path.basename(t))
            and _CODE.search(t) and os.path.isfile(_candidate_path(root, t))}


def _candidates(m, path):
    """Advisory links stay outside tests_for, which also grants test scope and feeds close checks.
    Follow one explicit generator edge. A folder match alone is too broad to carry across it."""
    result = {}
    pages = {page: src for page, src in m.get("generated_from", {}).items() if path in (page, src)}
    if pages:
        result["generated_from"] = pages
        related = (set(pages) | set(pages.values())) - {path}
        tests = sorted(_exact_tests(m, related))
        if tests:
            result["related_tests"] = tests
    inline = m.get("inline_tests", {})
    source = pages.get(path, path)
    if source in inline:
        result["inline_tests"] = {source: inline[source]}
    return result


def _history(root, days):
    """One walk per Git cutoff. A subject can itself look like a path, so keep it out of the file lists."""
    log = _git(root, "log", f"--since={days}.days", "--name-only", "-z", "--format=%x01%s", fail=None)
    parsed = c.git_log_names(log)
    if parsed is None:  # hot-file hints only (display): an unread history gives none, shown as none
        return []
    return [(subject, "\n".join(names)) for subject, names in parsed]


def build(p):
    root = p.root
    listed = c.git_paths(_git(root, "ls-files", "-z", fail=None))
    if listed is None:  # the map is every tracked file: a map from a partial list would miss its witnesses
        raise ChangeReadError("git could not list the tracked files: no map is built. Retry.")
    files = listed
    tracked = set(files)  # T-2838: once, not per churn line
    recent = _history(root, 180)
    churn = collections.Counter(f for _, paths in recent for f in paths.splitlines() if f and f in tracked)
    fixy = _fixy(recent, tracked)
    del recent
    layout = collections.Counter(f.split("/", 1)[0] + "/" if "/" in f else "." for f in files)
    big = next((d for d, n in layout.items() if d != "." and n > 0.6 * len(files)), None)
    if big:  # one folder holds most of the repo: show what's inside it instead
        del layout[big]
        layout.update("/".join(f.split("/")[:2]) + "/" if f.count("/") >= 2 else big for f in files if f.startswith(big))  # not a list: a path or word fragment, not a list
    links = _test_links(root, files, tracked)
    lib = _lib(root, files)
    year = _history(root, 365)
    return {"version": VERSION, "head": _git(root, "rev-parse", "HEAD").strip(), "root": root, "gates": _gates(root, files, c.read_meta(p).get("checks") or []),
            "layout": layout.most_common(12), "entry": [f for f in files if _ENTRY.search(f)][:8],
            "hot": [f for f, _ in churn.most_common(HOT)], "tests": links, "files": len(files),
            **_discovery(root, files, tracked),
            "ci": _ci(root, files), "pairs": _co_change(year, tracked), "fixy": fixy,
            "broke": _broke(p, tracked, year), "lib": [x["name"] for x in lib],
            "imports": import_index(root, [f for f in files if _TEST.search(f) and f.endswith(".py")]),
            "lib_cards": lib, "lib_stamp": _cards_stamp()}


def _cards_stamp():
    """How many stack cards there are: a Sampo update that adds cards rebuilds the map's list (a few listdirs)."""
    root = os.path.join(c.PLUGIN_ROOT, "skills", "library", "cards")
    try:
        return sum(len(os.listdir(os.path.join(root, d))) for d in os.listdir(root))
    except OSError:
        return 0


def _lib(root, files):
    try:
        from sampo import lib as slib
        return slib.for_map(root, files)
    except Exception:  # the library is a hint: never the map
        return []


_CI_FILE = c.lazy(r"^(\.github/workflows/[^/]+\.ya?ml|\.gitlab-ci\.yml)$")
_CI_RUN = c.lazy(r"(?m)^\s*(?:-\s+)?(?:run:\s*|-\s+)(?![|>])([^#\n]*\b(test|lint|check|typecheck|vet|clippy|fmt|"
                 r"format|build|mypy|ruff|flake8|eslint|pytest|tox)\b[^#\n]*)$")


def _ci(root, files):
    """R3 (mirror CI): the check-like commands the CI workflows run, so local gates can match what CI enforces."""
    found = []
    for f in (f for f in files if _CI_FILE.match(f)):
        try:
            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                found += [m.group(1).strip().strip("'\"") for m in _CI_RUN.finditer(fh.read())]
        except OSError:
            pass
    return list(dict.fromkeys(x for x in found if not x.startswith(("uses:", "name:"))))[:12]


def _co_change(history, files, min_together=3, share=0.6):
    """R2 (companion edits): {file: [files it changed with in ≥ 60% of its last year's commits, ≥ 3 times]}."""
    alone, together = collections.Counter(), collections.Counter()
    for _, paths in history:
        names = sorted({f for f in paths.split("\n") if f in files})
        if not 2 <= len(names) <= 20:  # a sweeping commit says nothing about companions
            alone.update(names)
            continue
        alone.update(names)
        together.update((a, b) for a in names for b in names if a != b)
    pairs = {}
    for (a, b), n in together.items():
        if n >= min_together and n / alone[a] >= share:
            pairs.setdefault(a, []).append(b)
    return {a: sorted(bs)[:3] for a, bs in pairs.items()}


def drift(root, top=8, owed_min=2.0, min_together=3, share=0.5):
    """T-2073: files the recent commits would normally have brought along, learned from the repo's history, not a
    list: for each commit since file B last changed, B is owed max P(B|A) over that commit's files A (P from the last
    year's commits of at most 20 files, pairs seen 3+ times, B in at least half of A's commits: a file in every commit, like a
    changelog, says nothing about the rest). [(B, owed, the A that owes most, how many of those
    commits had it, P(B|A))] for files still present and owed at least owed_min, most owed first; None when git fails."""
    r = c._git(root, "log", "--since=365.days", "--name-only", "-z", "--format=%x01", timeout=30, proc=True)
    parsed = c.git_log_names(r.stdout) if r.returncode == 0 else None
    if parsed is None:
        return None  # no git or no history: unknown, never "nothing owed"
    commits = [sorted(set(names)) for _, names in parsed if names]  # newest first
    alone, together = collections.Counter(), collections.Counter()
    for names in commits:
        alone.update(names)
        if len(names) <= 20:  # a sweeping commit says nothing about companions
            together.update((a, b) for a in names for b in names if a != b)
    partners = collections.defaultdict(dict)
    for (a, b), n in together.items():
        if n >= min_together and n / alone[a] >= share:
            partners[a][b] = n / alone[a]
    owed, why, seen = collections.Counter(), collections.defaultdict(collections.Counter), set()
    for names in commits:
        seen.update(names)  # a file changed here or later owes nothing for this commit
        best = {}
        for a in names:
            for b, pr in partners.get(a, {}).items():
                if b not in seen and pr > best.get(b, (0, ""))[0]:
                    best[b] = (pr, a)
        for b, (pr, a) in best.items():
            owed[b] += pr
            why[b][a] += 1
    out = []
    for b, n in owed.most_common():
        if n < owed_min or len(out) >= top:
            break
        if os.path.exists(os.path.join(root, b)):
            a, k = why[b].most_common(1)[0]
            out.append((b, n, a, k, partners[a][b]))
    return out


_FIXY = c.lazy(r"\b(fix(es|ed)?|revert(ed)?|bugs?|hotfix)\b", re.I)


def _fixy(history, files):
    """Hotspots (wild C18): {file: n} for files in 3+ fix/revert/bug commits of the last 180 days, worst first, 50 at most.
    A sweeping commit (over 20 files) says nothing about one file."""
    n = collections.Counter()
    for subject, rest in history:
        names = {f for f in rest.split("\n") if f in files}
        if _FIXY.search(subject) and len(names) <= 20:
            n.update(names)
    return {f: k for f, k in n.most_common(50) if k >= 3}


def _broke(p, files, history):
    """T-2148: {file: [test files]} from closed baseline-red tasks: each file its fix commit (subject naming "(ID)")
    changed outside tests, pointed at the tests the gate named failing. A hub file (MASTER.md, in every task's pairs)
    carries no co-change signal, yet an edit to it broke test_docs once (T-2147): this brings that test back.
    A fix's docs (its CHANGELOG line) are a record, not the cause, unless docs were all the fix changed; then a doc
    links only to a test whose source names it (test_docs reads MASTER.md, not CHANGELOG.md). Archived tasks count."""
    named, tests = {}, [f for f in files if _TEST.search(f)]
    for b in c.load_briefs(p, include_archive=True):
        if not (b.meta.get("baseline") and b.status == "done"):
            continue
        # T-3039: the "Captured by sampo check" note is its own line, kept out of Raw request: the names end at the period
        # that ends the line (a baseline written before the filter still has " Captured" after it)
        m = re.search(r"` fails (.+?)\.(?: Captured|[ \t]*$)", b.section("Raw request"), re.M)
        segs = set()
        for n in (m.group(1).replace(" …", "").split(", ") if m else []):  # a/test_x.py::t, tests.test_x.C.t
            segs |= {n.split("::")[0], *re.split(r"[./:]+", n)}
        hit = [f for f in tests if f in segs or os.path.basename(f).rsplit(".", 1)[0] in segs]
        if hit:
            named[b.id] = hit
    out = collections.defaultdict(set)
    if named:
        # Exclude unrelated subjects before resolving paths and timestamps for their touched events.
        # Keep the whole commit's file count, including untracked-since and deleted files.
        candidates = []
        for subject, rest in history:
            match = c.SQUASH_LANDING.search(subject)
            if not match or match[1] not in named:
                continue
            changed = [f for f in rest.split("\n") if f]
            if 0 < len(changed) <= 20:
                candidates.append((subject, changed))
        # T-6345: a name is insufficient. Confirm the exact task touched a changed file in one read (T-7686).
        touched = c.squash_touches(p, [s for s, _ in candidates])
        for subject, changed in candidates:
            tid = c.squash_task(subject, changed, touched)
            if tid not in named:
                continue
            fixed = [f for f in changed if f in files and not _TEST.search(f)]
            code = [f for f in fixed if not f.endswith(".md")]
            for f in code:
                out[f].update(named[tid])
            for f in [] if code else fixed:
                out[f].update(t for t in named[tid] if os.path.basename(f) in _source(p.root, t))
    return {f: sorted(ts) for f, ts in out.items() if ts}


def _source(root, rel):
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


VERSION = 26  # T-6010: nested manifests give gates beside a root one of their kind
# T-6010: a subfolder's manifest gives its gates (npm --prefix, cargo --manifest-path, go -C, make -C)
# T-14772: matching Rust filenames cannot join sibling packages


def _map_path(p):
    return c.lane_map_file(p.dir, p.root) if getattr(p, "lane", None) else os.path.join(p.dir, "map.json")


def _cached(p, path):
    try:
        with c.open_regular(path) as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(m, dict) or m.get("version") != VERSION or (getattr(p, "lane", None) and m.get("root") != p.root):
        return None
    return m


_RUN_ALL = re.compile(r"(?:run(?:_tests?)?|run_?tests)\.py$")


def example_test(text, cwd=None, probe=False):
    """T-8613: a usage example (text) with its `python3 -m pytest` call replaced by this repo's own test command, so a copied
    call runs where pytest is not installed: the first test gate of the project's cached map or, with probe and no cached map,
    of its files. A repo whose gate is pytest, or that names none, keeps the text. A hint never fails: any trouble keeps it."""
    if "python3 -m pytest" not in text:
        return text
    try:
        p = c.find_project(cwd or os.getcwd())
        m = _cached(p, _map_path(p)) if p else None
        if m is None and not (p and probe):
            return text
        files = None if m else c.git_paths(_git(p.root, "ls-files", "-z", fail=None))
        if m is None and files is None:  # git could not list the files, so the repo's own command is not known
            return text
        gates = m.get("gates") or [] if m else _gates(p.root, files, [])
    except Exception:
        return text
    gate = next((g for g in gates if re.search(r"\btest|pytest|unittest", g) and not re.search(r"[\"'$`\\]", g)), "")
    if not gate or "pytest" in gate:
        return text
    named = f"{gate} test_x" if _RUN_ALL.search(gate) else gate
    return re.sub(r"python3 -m pytest -q(?: [\w/]+\.py)?", lambda _: named, text)


def load(p, rebuild=False, *, links_only=False, preview=False):
    """Load a current map. A caller needing just tests_for can avoid rebuilding unrelated data.
    A links-only miss never replaces the full map or writes a partial cache. A dry preview needs
    all test selection edges or must abstain. Never build or publish history on its behalf."""
    path = _map_path(p)
    m = _cached(p, path)
    head = _git(p.root, "rev-parse", "HEAD").strip()
    if rebuild or not m or m.get("head") != head or m.get("lib_stamp") != _cards_stamp():
        if preview:
            # No tracked tests means no name, import, co-change or past-failure test edges.
            # Otherwise a partial map could miss a witness. Don't rebuild history for a dry hint.
            names = c.git_paths(_git(p.root, "ls-files", "-z", fail=None))
            if not head or names is None or any(_TEST.search(f) for f in names):
                raise ChangeReadError("no current map for a linked-test preview")
            return {"tests": {}, "gates": _gates(p.root, names, c.read_meta(p).get("checks") or [])}
        if links_only:
            listed = c.git_paths(_git(p.root, "ls-files", "-z", fail=None))
            if listed is None:  # the links are read from every tracked file: refuse rather than link a partial set
                raise ChangeReadError("git could not list the tracked files: the test links can't be read. Retry.")
            return {"tests": _test_links(p.root, listed, set(listed))}
        m = build(p)
        encoded = json.dumps(m)  # ASCII by default, so one byte per character
        if len(encoded) > c._MAP_MAX_BYTES:
            # The hook refuses oversized maps. Never displace direct scope links with optional discovery.
            encoded = json.dumps({k: v for k, v in m.items() if k not in ("inline_tests", "generated_from")})
        c.write_atomic(path, encoded)
    return m


def _display_map(p, rebuild=False):
    """Only map and impact need discovery. When omitted for size, recover the entire set for display."""
    m = load(p, rebuild)
    if "inline_tests" not in m or "generated_from" not in m:
        listed = c.git_paths(_git(p.root, "ls-files", "-z", fail=None))
        if listed is None:  # discovery reads every tracked file: refuse rather than discover from a partial list
            raise ChangeReadError("git could not list the tracked files: the map's discovery can't run. Retry.")
        return {**m, **_discovery(p.root, listed, set(listed))}
    return m


_MARKED = c.lazy(r"^[ \t]*#[ \t]*map-links:[ \t]*(\S.*)$", re.M)


def _marked(root, test):
    """T-2838: files a test names on a '# map-links: PATH …' line, for a test that guards them without being named after
    them (it reads their source as text: test_core counts sandbox_env calls in louhi.py and long.py)."""
    try:
        with open(os.path.join(root, test), encoding="utf-8", errors="replace") as f:
            text = f.read(200_000)
    except OSError:
        return []
    return _marked_paths(text)


def _marked_paths(text):
    """Keep declared links identical for map construction, train neighbours and symbol narrowing."""
    links = []
    for line in _MARKED.findall(text):
        # Complete quotes disambiguate a path, including any comma inside them.
        # Leave ordinary words and the rest of an unmatched quote readable.
        words = re.findall(r"""(?:"([^"]+)"|'([^']+)'),?(?=\s|$)|(\S+)""", line)
        links.extend(double or single or raw for double, single, raw in words)
        # Preserve both spellings of an ambiguous unquoted comma before the next word.
        links.extend(raw[:-1] for _, _, raw in words[:-1] if len(raw) > 1 and raw.endswith(","))
    return links


def _folder_words(text):
    """Quoted directory names, also used on a pinned test during hunk proof."""
    return set(re.findall(r"""["']([^"'/\s]+)["']""", text))


def _folders(root, test, tops, prose=()):
    """T-2086: top-level folders a test names as a string literal ("site"), as "site/" links: test_design_lint lints
    all of site/ and is named after no file in it. The test's own folder (tests/, plugin/) would link everything.
    T-2267: also a mostly non-code folder beside the test's own (plugin/rules beside plugin/tests); a code folder
    (plugin/lib) links by file name only, or every lib edit would pull in each test that names "lib"."""
    path = os.path.join(root, test)
    try:
        if os.path.islink(path) or not _TEST.search(os.path.basename(test)):  # a fixture or helper under tests/
            return []
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read(200_000)
    except OSError:
        return []
    words = _folder_words(text)
    up, own = test.split("/", 1)[0], "/".join(test.split("/")[:2])  # not a list: a path or word fragment, not a list
    side = {d for d in prose if d.startswith(up + "/") and d != own and d.split("/", 1)[1] in words}
    return [d + "/" for d in sorted(words & (tops - {up}))] + [d + "/" for d in sorted(side)]


def tests_for(m, paths):
    """Tests linked by name to any of paths (files or globs), or naming a folder that holds one (T-2086)."""
    import fnmatch
    return sorted({t for t, srcs in m["tests"].items()
                   if any(fnmatch.fnmatch(s, g) or s == g.rstrip("/") or s.startswith(g.rstrip("*/") + "/")
                          or (s.endswith("/") and g.startswith(s)) for s in srcs for g in paths)})


IMPORT_ALL = 12  # T-13506: a changed module with at most this many importing tests runs all of them; a hub runs the ones naming a changed symbol
DRIVEN_CAP = 25  # T-13506: a change whose import edge still picks more than this adds none (the cost bound: cli.py's 209 importers)
_IMPORT = c.lazy(r"(?m)^[ \t]*(?:from[ \t]+sampo(?:\.(\w+)(?:\.\w+)*)?[ \t]+import\b[ \t]*"
                 r"|(?P<direct>import)[ \t]+(?=sampo\.))")


def _sampo_imports(text):
    """T-13506: module imports at any indentation, including wrapped lists and aliased imports.
    Inspect import lines alone. Never parse or import whole test modules to build this index."""
    out = set()
    if "sampo" not in text:
        return out
    for match in _IMPORT.finditer(text):
        if mod := match[1]:
            out.add(mod)
            continue
        start = match.end()
        wrapped = text.startswith("(", start)
        while start < len(text):
            end = text.find("\n", start)
            if end < 0:
                end = len(text)
            line = text[start:end].partition("#")[0].partition(";")[0].strip()
            for item in line.strip("()").split(","):
                words = item.split()
                if not words:
                    continue
                name = words[0]
                if match["direct"] is not None:
                    if not name.startswith("sampo."):
                        continue
                    name = name.split(".")[1]
                if name.isidentifier():
                    out.add(name)
            if ")" in line or not (wrapped or line.endswith("\\")):
                break
            start = end + 1
    return out


def import_index(root, tests):
    """T-13506: {test file: the sampo modules it imports at any depth} for the tests that import one (the map keeps it,
    read once per HEAD: the selector reads no test file per affected run)."""
    out = {}
    for t in tests:
        got = _sampo_imports(_source(root, t))
        if got:
            out[t] = sorted(got)
    return out


def driven_by_import(root, changed, symbols, imports, left=None):
    """T-13506: the test modules that import one of the changed sampo modules (plugin/lib/sampo/NAME.py) at any depth,
    sorted; imports is import_index's {test: modules}. A module with at most IMPORT_ALL importers runs all of them; a hub's
    run only those whose text names one of its changed symbols (symbols: {file: its changed names}). A hub whose changed
    names can't be told (None: module-level code changed) adds none: its importers are the cost, and its other edges
    still stand. A file whose picks pass DRIVEN_CAP runs the DRIVEN_CAP that call its changed names most, and left (a dict, when given)
    gets {file: how many were left out}; its other edges stand. A test that imports nothing changed is never picked."""
    stems = {}
    for f in changed:
        m = re.fullmatch(r"plugin/lib/sampo/(\w+)\.py", f)
        if m:
            stems[m.group(1)] = f
    found = {}
    for t, mods in (imports or {}).items():
        for s in set(mods) & set(stems):
            found.setdefault(stems[s], []).append(t)
    out = set()
    for f, tests in found.items():
        names = (symbols or {}).get(f)
        if len(tests) <= IMPORT_ALL:
            picked = set(tests)
        elif names:
            picked = {t for t in tests if any(re.search(r"\b" + re.escape(n) + r"\b", _source(root, t)) for n in names)}
        else:
            picked = set()
        if len(picked) > DRIVEN_CAP:  # T-13506: the cost bound holds; the tests that call the changed functions most go first
            if left is not None:
                left[f] = len(picked) - DRIVEN_CAP

            def calls(t):
                src = _source(root, t)
                return sum(len(re.findall(r"\b" + re.escape(n) + r"\(", src)) for n in names or ())
            picked = set(sorted(picked, key=lambda t: (-calls(t), t))[:DRIVEN_CAP])
        out |= picked
    return sorted(out)


_HUNK = c.lazy(r"(?m)^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def _bound(node):
    """Names a top-level assignment or import binds; None for module-level code that runs something (T-3306)."""
    import ast
    if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return {n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name)}
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        if any(a.name == "*" for a in node.names):  # binds names we can't list
            return None
        return {(a.asname or a.name).split(".")[0] for a in node.names}
    return None


def _defined(node):
    import ast
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {node.name}
    return _bound(node)


def _verbs(tree, names):
    """Verbs registered as add("verb", handler) or add("verb", lazy(mod, "cmd_x")) with a handler in names."""
    import ast
    out = set()
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "add" and len(n.args) >= 2
                and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)):
            continue
        h = n.args[1]
        if (isinstance(h, ast.Name) and h.id in names) or (
                isinstance(h, ast.Call) and isinstance(h.func, ast.Name) and h.func.id == "lazy" and len(h.args) >= 2
                and isinstance(h.args[1], ast.Constant) and h.args[1].value in names):
            out.add(n.args[0].value)
    return out


def _close(src, names):
    """names plus every top-level name whose code (body, defaults, decorators) mentions one, repeated until nothing
    is added, plus the verbs registered to a handler in the set (and x for a cmd_x). None when module-level code that
    runs something mentions one (T-3306 review: a dropped test hides a regression, so over-select)."""
    import ast
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return None
    names, seen = set(names), True
    while seen:
        seen = False
        for node in tree.body:
            if not any(isinstance(x, ast.Name) and x.id in names for x in ast.walk(node)):
                continue
            if (d := _defined(node)) is None:
                if not isinstance(node, ast.Expr):  # a bare docstring mentions nothing
                    return None
                continue
            if not d <= names:
                names |= d
                seen = True
    names |= {n[4:] for n in names if n.startswith("cmd_")}
    return names | _verbs(tree, names)


def _line_nodes(tree, lines):
    """Pair each changed line with its first enclosing module statement.
    End lines are ordered, including ties on one line. Check the start too
    to leave gaps between statements unmapped. Lines may arrive in any order."""
    from bisect import bisect_left
    ends = [x.end_lineno for x in tree.body]
    for n in lines:
        i = bisect_left(ends, n)
        yield n, tree.body[i] if i < len(ends) and _first(tree.body[i]) <= n else None


def _names_at(src, lines):
    """Symbols of the top-level defs, classes and bindings that source lines `lines` (1-based) touch; None when one
    can't be told (syntax error, a docstring or code that runs at module level)."""
    import ast
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return None
    rows, found = src.splitlines(), set()
    for n, node in _line_nodes(tree, lines):
        if node is None:  # between nodes: a blank line or comment is nothing, anything else we can't place
            if 0 < n <= len(rows) and rows[n - 1].strip() and not rows[n - 1].lstrip().startswith("#"):
                return None
            continue
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            found.add(node.name)
            for sub in getattr(node, "body", []) if isinstance(node, ast.ClassDef) else []:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub.lineno <= n <= sub.end_lineno:
                    found.add(sub.name)
        elif (b := _bound(node)) is not None:
            found |= b
        else:
            return None
    return found


def _diff_lines(root, base, tree, paths):
    """{path: (old text, new text, old lines, new lines)} for each of paths that differs between `base` and git tree
    `tree` in both (one `git diff -U0`; the lines 1-based); a path missing from either side or the diff is left out."""
    out = {}
    if not tree or not paths:
        return out
    diff = c._git(root, "diff", "-U0", "--no-renames", base, tree, "--", *paths, timeout=300, fail=None)
    if not diff:
        return out
    parts = re.split(r"(?m)^diff --git ", diff)
    for p in paths:
        sec = next((s for s in parts if s.startswith(f"a/{p} b/{p}\n")), None)
        if sec is None or not _HUNK.search(sec):
            continue
        old = c._git(root, "show", f"{base}:{p}", fail=None)
        new = c._git(root, "show", f"{tree}:{p}", fail=None)
        if old is None or new is None:
            continue
        ranges = ([], [])
        for a, b, x, y in _HUNK.findall(sec):
            ranges[0].extend(range(int(a), int(a) + int(b or 1)) if b != "0" else [])
            ranges[1].extend(range(int(x), int(x) + int(y or 1)) if y != "0" else [])
        out[p] = (old, new, *ranges)
    return out


def changed_symbols(root, base, tree, paths):
    """{path: set of top-level names (and methods) | None}: the names whose lines differ between `base` and git tree
    `tree`, from one `git diff -U0` mapped through ast on both versions, then closed over in-file use (_close); None
    when that can't be told, so the caller falls back to the whole file (T-3306)."""
    out = {p: None for p in paths}
    for p, (old, new, lo, ln) in _diff_lines(root, base, tree, paths).items():
        olds, news = _names_at(old, lo), _names_at(new, ln)
        if olds is None or news is None:
            continue
        names = olds | news
        co, cn = _close(old, names), _close(new, names)
        out[p] = None if co is None or cn is None else co | cn
    return out


_FUNC = ("FunctionDef", "AsyncFunctionDef")


def _first(node):
    return min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])


def _quals_at(tree, rows, lines):
    """(function qualnames, class prefixes, bound names) that source lines `lines` touch, as the test runner's record
    names them (runcover: "f", "K.meth"; a nested def is its outer function's): a function's lines (decorators and
    signature too) are its own; a class's own lines (header, attributes, a nested class) are every method's, and bind
    the class's name; a top-level assignment or import binds its names. None when one can't be told: module code that
    runs something, a docstring."""
    import ast
    quals, prefixes, bound = set(), set(), set()
    for n, node in _line_nodes(tree, lines):
        if node is None:  # between nodes: a blank line or comment is nothing, anything else we can't place
            if 0 < n <= len(rows) and rows[n - 1].strip() and not rows[n - 1].lstrip().startswith("#"):
                return None
        elif type(node).__name__ in _FUNC:
            quals.add(node.name)
        elif isinstance(node, ast.ClassDef):
            sub = next((s for s in node.body if type(s).__name__ in _FUNC and _first(s) <= n <= s.end_lineno), None)
            if sub is not None:
                quals.add(f"{node.name}.{sub.name}")
            else:
                prefixes.add(node.name)
                bound.add(node.name)
        elif (b := _bound(node)) is not None:
            bound |= b
        else:
            return None
    return quals, prefixes, bound


def _reach(tree, quals, prefixes, bound):
    """quals and prefixes plus the top-level code that reads a bound name, repeated until nothing is added: a def
    reading one is run with the new value (its own record names it; its callers' records name it too, so no caller is
    added); a class reading one (a base, an attribute) is every method's and binds its name; an assignment or import
    reading one binds its names. None when module code that runs something reads one."""
    import ast
    reads = [{x.id for x in ast.walk(node) if isinstance(x, ast.Name)} for node in tree.body] if bound else []
    seen = bool(bound)
    while seen:
        seen = False
        for node, names in zip(tree.body, reads):
            if names.isdisjoint(bound):
                continue
            if type(node).__name__ in _FUNC:
                quals.add(node.name)
            elif isinstance(node, ast.ClassDef):
                prefixes.add(node.name)
                seen |= node.name not in bound
                bound.add(node.name)
            elif (b := _bound(node)) is not None:
                seen |= not b <= bound
                bound |= b
            else:
                return None
    return quals, prefixes


def _methods(tree):
    import ast
    return {f"{k.name}.{s.name}" for k in tree.body if isinstance(k, ast.ClassDef)
            for s in k.body if type(s).__name__ in _FUNC}


def _ran_quals(old, new, lo, ln):
    """(function qualnames, class prefixes) a change from source old to new reaches (both versions mapped and closed
    over bindings; a method added or removed is its class's, as it may now hide or show a base's), None when it can't
    be told."""
    import ast
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            to, tn = ast.parse(old), ast.parse(new)
    except (SyntaxError, ValueError, RecursionError):
        return None
    a, b = _quals_at(to, old.splitlines(), lo), _quals_at(tn, new.splitlines(), ln)
    if a is None or b is None:
        return None
    quals, prefixes, bound = a[0] | b[0], a[1] | b[1], a[2] | b[2]
    for m in _methods(to) ^ _methods(tn):
        prefixes.add(m.split(".")[0])
        bound.add(m.split(".")[0])
    ra, rb = _reach(to, set(quals), set(prefixes), set(bound)), _reach(tn, set(quals), set(prefixes), set(bound))
    if ra is None or rb is None:
        return None
    return ra[0] | rb[0], ra[1] | rb[1]


_PARSER_FN = "_build_parser"


def parser_labels(fn):
    """T-5100: the verb each statement of a module-level `_build_parser` belongs to, one label per statement of fn's body:
    a verb's name, "" for a statement every verb shares (or that registers verbs by name), None before the first verb is
    registered (also shared). The same rule as plugin/tests/run.py's _verb_units, which splits the builder's hash per verb
    for the run cache's `_build_parser@VERB` keys (run.py imports no sampo module, so the rule is written twice and
    test_parser_segments holds both to the same segments on the real cli.py)."""
    import ast
    label, verb, owners = [], None, {}
    defs = {f.name for f in fn.body if isinstance(f, ast.FunctionDef)}
    adds = {f.name for f in fn.body if isinstance(f, ast.FunctionDef) and any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "add" for n in ast.walk(f))}
    for s in fn.body:
        calls = [] if isinstance(s, ast.FunctionDef) else [
            n for n in ast.walk(s) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "add"]
        if calls:
            direct = isinstance(s, (ast.Expr, ast.Assign)) and s.value is calls[0] and len(calls) == 1
            arg = calls[0].args[0] if direct and calls[0].args else None
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                verb = arg.value
                label.append(verb)
                if isinstance(s, ast.Assign):
                    owners.update({t.id: verb for t in s.targets if isinstance(t, ast.Name)})
                continue
            label.append("")
            verb = ""
            owners.clear()
        else:
            names = {n.id for n in ast.walk(s) if isinstance(n, ast.Name)}
            registers = (isinstance(s, (ast.Expr, ast.Assign)) and isinstance(s.value, ast.Call)
                         and isinstance(s.value.func, ast.Name) and s.value.func.id in defs
                         and bool(s.value.args) and isinstance(s.value.args[0], ast.Constant))
            owned = {owners[n] for n in names if n in owners}
            if verb is None:
                label.append(None)
            elif verb:
                who = verb if registers else (next(iter(owned)) if len(owned) == 1 else "")
                if registers and s.value.func.id in adds:
                    who = s.value.args[0].value
                label.append(who)
                if isinstance(s, ast.Assign):
                    for t in s.targets:
                        if isinstance(t, ast.Name):
                            if who:
                                owners[t.id] = who
                            else:
                                owners.pop(t.id, None)
            else:
                label.append("")
    return label


def _parser_touch(src, lines):
    """The verbs of `_build_parser` that source lines `lines` fall in, or None when a changed line is outside the
    function (code, not a blank line or comment), in a statement every verb shares, or the function is not there."""
    import ast
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(src)
    except (SyntaxError, ValueError, RecursionError):
        return None
    matches = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == _PARSER_FN]
    if len(matches) != 1:
        return None
    fn = matches[0]
    rows, labels = src.split("\n"), parser_labels(fn)
    # A line can hold several statements. Keep all their verbs, and fail wide on a shared one.
    for n in lines:
        owners = [lb for lb, stmt in zip(labels, fn.body) if _first(stmt) <= n <= stmt.end_lineno]
        if not owners:
            if 0 < n <= len(rows) and (not rows[n - 1].strip() or rows[n - 1].lstrip().startswith("#")):
                continue
            return None
        if not all(owners):
            return None
    parts = collections.defaultdict(list)
    for stmt, label in zip(fn.body, labels):
        parts[label or ""].append(ast.dump(stmt))
    return parts


def parser_segments(old, new, lo, ln):
    """T-5100: changed verb segments, or None for a shared or uncertain edit. Compare both partitions:
    rebinding a parser can also change the owner of a statement outside the diff."""
    a, b = _parser_touch(old, lo), _parser_touch(new, ln)
    if a is None or b is None or a.get("") != b.get(""):
        return None
    return {v for v in a.keys() | b.keys() if a.get(v) != b.get(v)}


def _run_cache(root):
    """The test runner's cache for root's repo, (paths, classes), or None: run.py's format is {"paths": [key, ...],
    "classes": {id: [[digest, tests, [index, ...]], ...]}}, one file per repo (its git common dir) under the user's
    cache folder."""
    common = c._git(root, "rev-parse", "--path-format=absolute", "--git-common-dir", fail=None)
    if not common:
        return None
    import hashlib
    cache = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"), "sampo",
                         "run-cache", hashlib.sha1(os.fsencode(os.path.realpath(common.strip()))).hexdigest()[:16] + ".json")
    try:
        with open(cache, "rb") as f:
            if f.read(11) == b"RUNCACHE 2\n":  # T-9091: run.py's layout 2, a header line then one blob per class
                from array import array
                head = json.loads(f.readline())
                base = f.tell()
                classes = {}
                for cid, (off, n) in head["index"].items():
                    f.seek(base + off)
                    records = json.loads(f.read(n))
                    # A large suite stores millions of repeated path IDs. Retain their order
                    # and multiplicity without keeping a Python integer per dependency.
                    for row in records:
                        row[2] = array("I", row[2])
                    classes[cid] = records
                return head["paths"], classes
            f.seek(0)
            d = json.loads(f.read())  # layout 1: one JSON object
        return d["paths"], d["classes"]
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError):
        return None


def broad(root, share=0.1):
    """T-4288: (recorded classes, [(path, classes)]) for the files at least `share` of the classes with a function
    record depend on as a whole (read, or only stat'ed: the recorder can't tell what a stat was for), most shared
    first. An edit to one reruns all of those classes and puts their test files in every affected set, so a file here
    that isn't a test helper names a reader worth a look: 630 of 1,667 classes held every plugin/lib/sampo file whole
    because task new's covered note stat'ed the package for its cache. Each class by its newest record (the first of
    the three run.py keeps): what it reads now. No cache: (0, [])."""
    got = _run_cache(root)
    if not got:
        return 0, []
    table, classes = got
    fn = {i for i, k in enumerate(table) if "::" in k}
    whole = {i for i, k in enumerate(table) if i not in fn and k[:1] not in ("?", "*", "\0") and not k.endswith("/")}
    n, total = collections.Counter(), 0
    for recs in classes.values():
        new = next((r[2] for r in recs if not fn.isdisjoint(r[2])), None)
        if new:
            total += 1
            n.update(whole.intersection(new))
    need = max(1, share * total)
    return total, sorted(((table[i], k) for i, k in n.items() if k >= need), key=lambda x: (-x[1], x[0]))


def _names_changelog(root, rel):
    """T-5587: True when the test file `rel` (under root) says CHANGELOG anywhere, or can't be read (keep the test)."""
    if not rel:
        return True
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
            text = f.read(c.TEST_TEXT_MAX + 1)
        return "CHANGELOG" in text or len(text) > c.TEST_TEXT_MAX  # the part that was not read may say it
    except OSError:
        return True


_RAN = "\0ran:"  # tests/run.py's RAN: a function a class ran of a file it also read whole
# T-3939: code that reads every module of a folder only to hash it: (the function, the folder). The guard's index does so
# for each class that drives a hook: 530 of 6,084 classes held every library module whole, so any edit to one chose them all
_SWEEPERS = (("plugin/lib/fmguard.py::_index_stamp", "plugin/lib/"),)


def ran_tests(root, base, tree, paths, detail=None, by_class=None, recorded=None, untouched=None, swept=None):
    """T-3603: the test files of the classes the test runner's cache (plugin/tests/run.py: per class, what its last
    green runs read and the functions they ran) says ran a changed function of paths or read a changed file whole,
    between `base` and git tree `tree`: a test that drives code only through a hook's JSON or a child process (T-3670's
    test_firewall.OutlineFirst) names none of it, so no map link or symbol search finds it. A .py change that can't be
    told by function selects every class that ran any of the file. Only adds: a class without a record, or whose test
    file is gone, adds nothing. T-4288: detail gets {changed part: the classes it reached}. A .py read whole counts from
    a class's newest record only, and the cache is one file per repo, shared by every worktree: a green run of lane L1
    can push out the older record that showed a whole-file read L2's older test code still does, so L2's affected set may
    miss that class (function keys, probes and data files count from every record). The post-merge full verify catches
    what that gap lets through. T-5588: by_class gets {test file: the names of its classes selected}, and recorded
    {test module name: the names of every class the cache holds a record of}: what lets the caller name classes, not
    the module, and tell a class the cache never saw (it must run) from one that read nothing changed.
    T-3939: with `swept` (a dict, for a builder's own check), a class that read the changed files only because a hook it
    drove hashed the library (_SWEEPERS), and ran none of the changed functions, goes there ({test file: class names})
    and not into the answer. The merge gate asks without it and runs them."""
    got = _run_cache(root) if paths and tree else None
    if not got:
        return []
    table, classes = got
    if recorded is not None:
        for cid, recs in classes.items():
            head, _, name = cid.rpartition(".")
            if recs and head:
                recorded.setdefault(head.rpartition(".")[2], set()).add(name)
    changed, funcs, fn = set(paths), {}, set()
    other_functions = set()
    # T-3939: file -> its _RAN keys; those of a changed function; key -> folder; every _RAN key (a record without one may
    # be from before they were kept: it can't say what its class ran of a file read whole)
    beside, ran_hits, sweepers, notes = {}, set(), {}, set()
    for i, k in enumerate(table):
        if k.startswith(_RAN):
            notes.add(i)
            f, _, q = k[len(_RAN):].partition("::")
            sweepers.update({i: folder for name, folder in _SWEEPERS if k == _RAN + name})
            if f in changed:
                beside.setdefault(f, []).append((i, q))
            continue
        f, sep, q = k.partition("::")
        sweepers.update({i: folder for name, folder in _SWEEPERS if k == name})
        if sep:
            fn.add(i)
            if f in changed and f.endswith(".py"):
                funcs.setdefault(f, []).append((i, q))
    hits = {i for i, k in enumerate(table) if k in changed or (k[:1] == "?" and k[1:] in changed)}
    lines = _diff_lines(root, base, tree, sorted(set(funcs) | (set(beside) if swept is not None else set())))
    for f, keys in beside.items() if swept is not None else ():
        reach = _ran_quals(*lines[f]) if f in lines else None
        heads = reach and reach[0] | reach[1]
        ran_hits.update(i for i, q in keys if reach is None or (q and (
            q.partition("@")[0] in heads or any(q.startswith(s + ".") for s in heads))))
    for f, keys in funcs.items():  # a file added, deleted or not text (no lines) is told by file
        reach = _ran_quals(*lines[f]) if f in lines else None
        heads = reach and reach[0] | reach[1]
        if untouched is not None and len(changed) == 1 and heads:
            other_functions = {i for i, q in keys if q and "@" not in q}
        segmented = heads and _PARSER_FN in heads and any(q.startswith(_PARSER_FN + "@") for _, q in keys)
        segs = parser_segments(*lines[f]) if segmented else None
        for i, q in keys:
            if q.startswith(_PARSER_FN + "@") and reach is not None:
                if _PARSER_FN in heads and (segs is None or q.partition("@")[2] in segs):
                    hits.add(i)
                continue
            if reach is None or (q and (q in heads or any(q.startswith(s + ".") for s in heads))):
                hits.add(i)
    out = set()
    star = next((i for i, k in enumerate(table) if k == "*"), -1)
    chlog = next((i for i, k in enumerate(table) if k == "CHANGELOG.md"), -1)
    wholepy = {i for i in hits if i not in fn and table[i].endswith(".py") and table[i][:1] != "?"}  # a probe is no read
    # Readers share the same dependency keys. Split a candidate at most once
    # per selection, preserving the original tie order for namesakes.
    basenames = [None] * len(table) if hits else []
    for cid, recs in classes.items() if hits else ():
        # a record from before function keys names each module the class imported as read whole: only a newer one counts
        # (T-3711: as a fallback it selected nearly every class for any change until a full re-record). T-4554: one
        # holding "*" is a newer one that ran its code in a child the recorder couldn't follow (the hook or the CLI
        # through a launcher: test_sampo_spelling.Spelling): no function key can name, so the files it read whole do
        # Most records reach a function early and never contain the star.
        live = [r for r in recs if not fn.isdisjoint(r[2]) or star in r[2]]
        if not live:
            continue
        # T-4288: a .py read whole counts from the class's newest record only (run.py keeps three, newest first): the
        # functions it ran still count from all three, and a class that stopped stat'ing or opening a source file
        # stops being selected by every edit to it at its next green run, not three runs later
        idx = set(live[0][2]).union(i for r in live[1:] for i in r[2] if i not in wholepy)
        reach = hits.intersection(idx)
        if not reach:
            # T-5101: newest record only, on a single mapped edit. A record of other functions
            # is a candidate, never proof by itself. The caller must check its digest and the whole class list.
            if other_functions and recs[0] is live[0] and star not in idx and not other_functions.isdisjoint(live[0][2]):
                untouched[cid] = (recs[0][0], recs[0][1], [table[i] for i in recs[0][2]])
            continue
        mod = cid.rsplit(".", 1)[0].rpartition(".")[2] + ".py"  # run.py's id: the TestCase's module, then its name
        own = None
        for i in idx:
            if basenames[i] is None:
                basenames[i] = "" if i in notes else os.path.basename(table[i].partition("::")[0])
            if basenames[i] == mod:
                own = table[i].partition("::")[0]
                break
        # T-5587: CHANGELOG.md (every lane appends a line) is held by shared paths that stat or read it (the session
        # note, doctor's release age): only a class whose test file names CHANGELOG checks what it says
        if chlog in reach and not _names_changelog(root, own):
            reach = reach - {chlog}
            if not reach:
                continue
        if swept is not None and own and reach <= wholepy and not notes.isdisjoint(idx) and ran_hits.isdisjoint(idx):
            folders = tuple(folder for i, folder in sweepers.items() if i in idx)
            if folders and all(table[i].startswith(folders) for i in reach):
                swept.setdefault(own, set()).add(cid.rpartition(".")[2])
                continue
        if detail is not None:
            for i in reach:
                detail[table[i]] = detail.get(table[i], 0) + 1
        if own and c.TESTISH.search(mod) and os.path.isfile(os.path.join(root, own)):
            out.add(own)
            if by_class is not None:
                by_class.setdefault(own, set()).add(cid.rpartition(".")[2])
    return sorted(out)


def _context(text):
    # Apply the privacy boundary before any size cut could split a private term.
    return c.defang(c.redact_local(c.redact(text)))


def render(m, *, commands=False):
    """Model context by default. Only the local map command requests executable check details."""
    lines = [f"Project map ({m['files']} files, HEAD {m['head'][:8]}; data, rebuilt when HEAD moves):"]
    if commands:
        lines.append("gates: " + ("; ".join(m["gates"]) or "none found (fm check add '<cmd>')"))
    else:
        lines.append(f"gates: {len(m['gates'])} configured")
    lines.append("layout: " + ", ".join(f"{d} ({n})" for d, n in m["layout"]))
    if m["entry"]:
        lines.append("entry points: " + ", ".join(m["entry"]))
    if m["hot"]:
        lines.append("most changed (180 days): " + ", ".join(m["hot"]))
    if m["tests"]:
        tpairs, tmore = c.more(list(m["tests"].items()), 10)
        lines.append("tests → sources: " + "; ".join(f"{t} → {', '.join(s[:2])}" for t, s in tpairs)
                     + (f" ({tmore})" if tmore else ""))
    for path, names in list(m.get("inline_tests", {}).items())[:3]:
        lines.append(f"Rust test candidates in {path} · {c.joinmore(names, 3)}")
    for page, source in list(m.get("generated_from", {}).items())[:3]:
        lines.append(f"{page} generated from {source}")
    if commands and m.get("ci"):
        lines.append("CI runs: " + "; ".join(m["ci"]))
    if m.get("lib"):
        lines.append("stack cards: " + ", ".join(m["lib"]) + " (fm lib show NAME)")
    out = "\n".join(c.plain(x) for x in lines)
    if not commands:
        out = _context(out)
    return out if len(out) <= OUT_MAX else out[:OUT_MAX - 1] + "…"


def compact(p, limit=500):
    """T-0215: one line of the cached map for the session-start context, or None. Never builds in the hook (1.5 s on a
    7k-file repo): a missing or stale map starts a detached `fm map`, and the next session has it."""
    m = _cached(p, _map_path(p))
    head = _git(p.root, "rev-parse", "HEAD").strip()
    if (not m or m.get("head") != head or m.get("lib_stamp") != _cards_stamp()) and not os.environ.get("FOREMAN_NO_BACKGROUND"):
        try:
            subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "map", "--json"], cwd=p.root,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        except OSError:
            pass
    if not m:
        return None
    parts = [f"gates: {len(m['gates'])} configured"]
    if m["entry"]:
        parts.append(f"entry: {c.joinmore(m['entry'], 4)}")
    parts.append("layout: " + c.joinmore([f"{d} ({n})" for d, n in m["layout"]], 5))
    if m["tests"]:
        parts.append("tests→src: " + "; ".join(f"{t}→{s[0]}" for t, s in list(m["tests"].items())[:4] if s))
    if m.get("lib"):  # T-0933: before the tests, which the 500-char cut trims first
        parts.insert(-1 if m["tests"] else len(parts), "cards: " + ", ".join(m["lib"][:6]) + " (fm lib show NAME)")
    line = c.plain(f"Map ({m['files']} files{'' if m.get('head') == head else ', as of an older HEAD'}; fm map for "
                   f"more): " + " · ".join(parts))
    line = _context(line)
    return line if len(line) <= limit else line[:limit - 1] + "…"


COLD_DAYS = 90  # how far back "hot" looks


def cold(p, n=30):
    """T-0660: [(file, commits)] among the n files changed most in the last COLD_DAYS that no session in this project
    has read or edited (the events' Read and Edit targets): the hot path nobody has looked at."""
    try:
        log = subprocess.run(c.git_argv(p.root, "log", f"--since={COLD_DAYS} days ago", "--name-only", "-z", "--format="),
                             capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    listed = c.git_paths(log)
    if listed is None:  # a display list of cold files: an unread history shows none
        return []
    counts = collections.Counter(listed)
    seen = set()
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 50000):
        if e.get("kind") == "tool" and e.get("tool") in ("Read", "Edit") and e.get("project") == p.slug \
                and e.get("target"):
            t = str(e["target"])
            seen.add(os.path.relpath(t, p.root) if os.path.isabs(t) else t)
    return [(f, k) for f, k in counts.most_common(n) if f not in seen and os.path.isfile(os.path.join(p.root, f))]


def cmd_map(args):
    from sampo import cli
    p = cli.resolve(args)
    if not c.git_root(p.root):
        raise cli.UsageError("fm map needs a git repository")
    if getattr(args, "cold", False):
        rows = cold(p)
        made = None
        if rows and args.capture and not any(b.meta.get("source") == "cold" and b.status not in c.CLOSED
                                             for b in c.load_briefs(p)):  # one open item at a time
            files = c.joinmore([f for f, _ in rows], 8)
            with c.lock(p.dir):
                made = cli._create(p, f"Read the hot files no session has read: {c.fit(files, 160)}", "RESEARCH",
                                     "S", "captured", raw=f"Research debt (fm map --cold, T-0660): read and note what "
                                     f"each does — {files}. Local reading only.", source="cold")
                c.log_event(p, "capture", task=made.id, data={"source": "cold", "type": "RESEARCH"})
                c.regen_views(p)
        return cli.out(args, {"cold": [{"file": f, "commits": k} for f, k in rows], "captured": made.id if made else None},
                         (f"Hot files no session has read (commits in {COLD_DAYS} days):\n" + "\n".join(
                             f"  {f} ({k})" for f, k in rows[:20]) if rows else "Every hot file has been read.")
                         + (f"\nCaptured {made.id}." if made else ""))
    m = _display_map(p, args.rebuild)
    cli.out(args, m, render(m, commands=True))


def cmd_impact(args):
    """Likely tests (by name) and dependents (files that name the module) for a path."""
    from sampo import cli
    p = cli.resolve(args)
    m = _display_map(p)
    rel = os.path.relpath(os.path.abspath(args.path), p.root) if os.path.isabs(args.path) or os.path.exists(args.path) \
        else args.path
    stem = _name_stem(rel)
    users = [f for f in _git(p.root, "grep", "-l", "-w", "-I", "-e", stem).splitlines() if f != rel and _CODE.search(f)]
    tests = tests_for(m, [rel])
    shown, umore = c.more(users, 15)
    data = {"path": rel, "tests": tests, "dependents": users[:15]}
    hints = ""
    if candidates := _candidates(m, rel):
        data["candidates"] = candidates
        for page, source in list(candidates.get("generated_from", {}).items())[:8]:
            hints += f"\n  {page} generated from {source}"
        if related := candidates.get("related_tests"):
            hints += f"\n  Related test candidates · {c.joinmore(related, 8)}"
        for source, names in candidates.get("inline_tests", {}).items():
            hints += f"\n  Rust test candidates in {source} · {c.joinmore(names, 8)}"
    if targets := cargo_integrations(p.root, [rel]):
        data.setdefault("candidates", {})["cargo_tests"] = sorted(targets)
        hints += f"\n  Cargo integration test candidates · {c.joinmore(sorted(targets), 8)}"
    cli.out(args, data, c.plain_lines(f"{rel}\n  likely tests: {', '.join(tests) or 'none linked by name'}{hints}\n  mention "
                                 f"'{stem}': {', '.join(shown) or 'none'}{f' ({umore})' if umore else ''}"))


_COMMON_STEMS = {"index", "main", "init", "__init__", "utils", "util", "types", "setup", "config", "common", "helpers"}


def tour(p, b, since=None):
    """T-0248: the task's changed files (T-0885: or everything since `since`'s merge base with HEAD, uncommitted work
    included) in reading order — a file before the files that name it (fm impact's name-stem heuristic) — each with
    its +/- lines, the files it uses, the step being worked when it was last edited, and a review-risk verdict."""
    import graphlib
    commits = _git(p.root, "log", "--format=%H", "-F", f"--grep=({b.id}").split() if b and b.status == "done" else []
    if len(commits) == 1:  # finished and committed: its own commit, not everything since
        numstat = _git(p.root, "show", "--numstat", "--no-renames", "--format=", commits[0])
        diff = _git(p.root, "show", "--no-renames", "--format=", commits[0])
    else:
        base = _git(p.root, "merge-base", since, "HEAD").strip() if since else c.task_base(p.root, b)
        numstat = (c.task_diff(p.root, base, "--numstat", "--no-renames") or "") if base else ""
        diff = (c.task_diff(p.root, base, "--no-renames") or "") if base else ""
    sizes = {}
    for line in numstat.splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            sizes[parts[2]] = (int(parts[0]) if parts[0].isdigit() else 0, int(parts[1]) if parts[1].isdigit() else 0)
    files = sorted(sizes)
    texts = {}
    for f in files:  # ponytail: today's text of each file; read it at the commit if old tours start to mislead
        try:
            with open(os.path.join(p.root, f), encoding="utf-8", errors="replace") as fh:
                texts[f] = fh.read(200_000)
        except OSError:
            texts[f] = ""  # deleted
    usable = [g for g in files if _CODE.search(g) and not c.TESTISH.search(g) and len(_name_stem(g)) >= 4
              and _name_stem(g).lower() not in _COMMON_STEMS]  # a test uses code; "index" or "ui" names everything
    uses = {f: sorted(g for g in usable if g != f and re.search(rf"\b{re.escape(_name_stem(g))}\b", texts[f]))
            if _CODE.search(f) else [] for f in files}
    try:
        order = list(graphlib.TopologicalSorter(uses).static_order())
    except graphlib.CycleError:  # a cycle: the most-used first
        order = sorted(files, key=lambda f: (-sum(f in u for u in uses.values()), f))
    order = [f for f in order if _CODE.search(f)] + [f for f in order if not _CODE.search(f)]  # docs and data last
    first, touched = (sorted(b.first_evidence().items()), c.task_touches(p, b.id)) if b else ([], {})
    blocks = {(re.search(r"^diff --git a/.+? b/(.+)$", x, re.M) or [None, None])[1]: x
              for x in re.split(r"(?m)^(?=diff --git )", diff)}
    m, rows = load(p), []
    for f in order:
        at = touched.get(f)
        step = next((n for n, ts in first if at and ts >= at), None) if at else None
        add, rm = sizes.get(f, (0, 0))
        gone = not os.path.exists(os.path.join(p.root, f))
        risk, why, score = _risk(p, m, f, add, rm, gone, set(files), blocks.get(f, ""))
        rows.append({"path": f, "add": add, "del": rm, "uses": uses[f], "step": step, "deleted": gone, "risk": risk,
                     "why": why, "score": score})
    return rows


def _risk(p, m, f, add, rm, gone, changed, diff):
    """T-0885: (review | glance | skim, [reasons]) for one changed file, from signals Sampo already keeps."""
    if c.TESTISH.search(f):
        return ("review", [f"tests removed (−{rm})"], 3) if rm > 20 and add < rm / 2 else ("skim", ["test"], 0)
    if c.DOC.search(f):
        return "skim", ["docs"], 0
    if is_generated(os.path.join(p.root, f)):
        return "skim", ["generated"], 0
    why, score = [], 0
    hit = c.sensitive([f], diff)
    if hit:
        why.append(f"security-sensitive ({c.joinmore(hit, 3)})")
        score += 3
    if c._RUNS_ELSEWHERE.search(f) or c._MANIFEST.search(f):
        why.append("runs in CI, on install, as a hook or brings dependencies")
        score += 2
    if add + rm > 50:
        why.append(f"{add + rm} lines")
        score += 2 if add + rm > 200 else 1
    if _CODE.search(f) and not gone and not (set(tests_for(m, [f])) & changed) and not any(
            c.TESTISH.search(g) and _name_stem(g) == _name_stem(f) for g in changed):
        why.append("no test changed with it")
        score += 1
    if gone and _CODE.search(f):
        why.append("deleted code")
        score += 1
    if f in m.get("hot", []):
        why.append("a hot file (changed often)")
        score += 1
    return ("review" if score >= 3 else "glance" if score else "skim"), why or ["small, with its test"], score


def cmd_tour(args):
    from sampo import cli
    p = cli.resolve(args)
    if not args.id and not args.since:
        raise cli.UsageError("fm tour ID (a task's changes) or fm tour --since REF (everything since REF, e.g. main)")
    b = cli.need_brief(p, args.id) if args.id else None
    if args.since and not _git(p.root, "merge-base", args.since, "HEAD").strip():
        raise cli.UsageError(f"no common history with {args.since}")
    rows, name = tour(p, b, args.since if not b else None), b.id if b else f"since {args.since}"
    text = "\n".join(
        f"{i}. [{r['risk']}] {r['path']}  +{r['add']} −{r['del']}" + (" (deleted)" if r["deleted"] else "")
        + (f"  step {r['step']}" if r["step"] else "") + (f"  — {'; '.join(r['why'])}" if r["risk"] != "skim" else "")
        + (f"  — uses {', '.join(r['uses'])}" if r["uses"] else "")
        for i, r in enumerate(rows, 1))
    group = lambda k: [r["path"] for r in sorted(rows, key=lambda r: -r["score"]) if r["risk"] == k]  # noqa: E731
    first = group("review")
    head = (f"Review first: {', '.join(first[:8]) or 'nothing'}{f' and {len(first) - 8} more' if len(first) > 8 else ''}"
            f" · glance: {len(group('glance'))} · "
            f"safe to skim: {len(group('skim'))} (tests, docs, generated, small tested changes)")
    cli.out(args, {"id": b.id if b else None, "since": args.since, "files": rows},
              c.plain_lines(f"{name}: {head}\nReading order (a file before the files that use it):\n{text}") if rows
              else f"{name}: no changes{' since it was focused' if b else ''}.")


_DEF = c.lazy(r"^(\s*)(?:(?:export|default|pub(?:\([\w:]+\))?|async|static|public|private|protected|abstract|final|"
              r"override|inline|unsafe|extern)\s+)*(def|class|function|fn|func|struct|enum|trait|impl|interface|"
              r"module|type|object)\s+([\w.$:<>]+)")


def outline(path, *, text=None):
    """[(first line, last line, depth, "kind name")] for a source file (T-0067): exact for Python (ast), by
    definition keywords and indentation for other languages."""
    import ast
    if text is None:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    lines = text.splitlines()
    heads = None  # T-0724: Markdown by its headings, a diff by its files
    if path.endswith((".md", ".markdown")):
        heads = [(i + 1, len(m.group(1)) - 1, m.group(2).strip()) for i, line in enumerate(lines)
                 if (m := re.match(r"(#{1,4})\s+(.+)", line))]
    elif path.endswith((".diff", ".patch")):
        heads = [(i + 1, 0, "file " + m.group(1)) for i, line in enumerate(lines)
                 if (m := re.match(r"diff --git a/\S+ b/(\S+)", line))]
    if heads is not None:
        return [(n, next((h[0] - 1 for h in heads[k + 1:] if h[1] <= d), len(lines)), d, name)
                for k, (n, d, name) in enumerate(heads)], len(lines)
    if path.endswith(".py"):
        try:
            out = []

            def walk(node, depth):
                for n in ast.iter_child_nodes(node):
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        out.append((n.lineno, n.end_lineno, depth, ("class " if isinstance(n, ast.ClassDef) else
                                                                    "def ") + n.name))
                        walk(n, depth + 1)
            walk(ast.parse(text), 0)
            return out, len(lines)
        except (SyntaxError, ValueError):
            pass
    hits = [(i + 1, len(m.group(1).expandtabs()), f"{m.group(2)} {m.group(3)}")
            for i, line in enumerate(lines) if (m := _DEF.match(line))]
    indents = sorted({h[1] for h in hits})
    out = []
    braces = path.endswith(_BRACE_LANGS)
    for k, (n, ind, name) in enumerate(hits):
        end = next((h[0] - 1 for h in hits[k + 1:] if h[1] <= ind), len(lines))
        while end > n and not lines[end - 1].strip():
            end -= 1
        if braces and (close := _brace_close(lines, n)) is not None:  # T-5626: the brace that closes it, not the indent
            end = close
        out.append((n, end, indents.index(ind), name))
    return out, len(lines)


OFFERS_FILE_MAX = 400_000  # bytes of a file offers() reads


def _signatures(path, text):
    """The public functions and classes of a source file, one line each with their arguments, in file order."""
    import ast
    if path.endswith(".py"):
        try:
            body = ast.parse(text).body
        except (SyntaxError, ValueError):
            return []
        out = []

        def add(node, dent):
            if node.name.startswith("_") and node.name != "__init__":
                return
            if isinstance(node, ast.ClassDef):
                out.append(f"{dent}class {node.name}({', '.join(ast.unparse(x) for x in node.bases)})".replace("()", ""))
                for x in node.body:
                    if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        add(x, dent + "  ")
            else:
                back = f" -> {ast.unparse(node.returns)}" if node.returns else ""
                out.append(f"{dent}def {node.name}({ast.unparse(node.args)}){back}")
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                add(node, "")
        return out
    lines = text.splitlines()
    return ["  " * depth + lines[n - 1].strip().rstrip("{ ") for n, _end, depth, _name in outline(path, text=text)[0]]


def offers(root, files, limit=8000):
    """TREE fault 4: what a plan or a check may name without guessing: the commands the README shows, then for each code
    file its public functions and classes with their arguments. At most limit characters; reading stops there, so a listing
    of a thousand files costs a few reads. Tests, records, credentials and links are left out. '' when there is nothing."""
    from sampo import lanes
    out, used = [], 0

    def add(line):
        nonlocal used
        line = c.fit(c.plain(line.replace("\t", "  ")).rstrip(), 200)
        if used + len(line) + 1 > limit:
            return False
        out.append(line)
        used += len(line) + 1
        return True

    def read(rel):
        full = os.path.join(root, rel)
        if os.path.islink(full) or lanes.is_credential(full):
            return ""
        try:
            with c.open_regular(full) as f:
                return c.redact(f.read(OFFERS_FILE_MAX).decode("utf-8", "replace"))
        except OSError:
            return ""
    guide = next((f for f in files if re.fullmatch(r"(?i)readme(\.\w+)?", f)), None)
    fenced, commands = False, []
    for line in read(guide).splitlines() if guide else ():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced and line.strip() or re.match(r"\s*\$ \S", line):
            commands.append("  " + line.strip())
    if commands:
        add(f"{guide} shows:")
        for line in commands[:30]:
            add(line)
    for rel in files:
        if not c.CODE.search(rel) or c.TESTISH.search(rel):
            continue
        rows = _signatures(rel, read(rel))
        if rows and not (add(f"{rel}:") and all(add("  " + r) for r in rows)):
            break
    return "\n".join(out)


_BRACE_LANGS = (".rs", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts", ".go", ".java", ".c", ".h", ".cc",
                ".cpp", ".hpp", ".cs", ".swift", ".kt")
_BRACE_TOKEN = re.compile(r'/\*|"(?:\\.|[^"\\])*"|`[^`]*`|\'(?:\\.|[^\'\\])\'|//.*|`')


def _brace_code(line, state):
    """T-14983: the code of one line with its comments and strings blanked. `state` is a one-item list carrying a block
    comment (ended by the marker) or a template literal left open at the end of the last line, so no brace inside them
    is read."""
    out, i = [], 0
    while i < len(line):
        if state[0]:
            end = line.find("*/" if state[0] == "comment" else "`", i)
            if end < 0:
                break
            state[0], i = None, end + (2 if state[0] == "comment" else 1)
            out.append(" ")
            continue
        m = _BRACE_TOKEN.search(line, i)
        if not m:
            out.append(line[i:])
            break
        out.append(line[i:m.start()] + " ")
        tok = m.group()
        if tok == "/*":
            state[0] = "comment"
        elif tok == "`":  # a template literal that runs past this line
            state[0] = "template"
        i = m.end()
    return "".join(out)
# T-8157: a JS/TS regex literal (after an operator or an open bracket) is no code: its ( [ { " are not read
_REGEX_LIT = re.compile(r"(^|[=(,:;!&|?\[{}]|\breturn)(\s*)/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/[a-zA-Z]*")


def _brace_close(lines, start):
    """T-5626: the 1-based line whose '}' closes the brace-delimited definition that starts on line START, from its
    own line on; None for a bodiless one (a trait method, a declaration ended by ';' before any '{'). Strings,
    comments and char literals are read past; a Rust lifetime ('a) is not a char literal. T-8157: a return type's
    object literal (`): { a: number } {`) is read past, and a Rust where clause is not taken for a bodiless one."""
    depth, opened, nest = 0, False, 0  # nest: the ( and [ still open, a signature's parameters (their { } and ; are none of the body's)
    typebr, prev, in_where = 0, "", False  # typebr: the depth in a return type's object literal; prev: last code char
    state = [None]  # T-14983: a block comment or template literal open at the end of the last line read
    for i in range(start - 1, len(lines)):
        line = _REGEX_LIT.sub(r"\1\2 ", lines[i])
        if not opened and re.match(r"\s*where\b", line):
            in_where = True  # a Rust where clause's bounds come before the body's '{', on lines of their own
        for ch in _brace_code(line, state):
            if ch.isspace():
                continue
            if typebr:
                typebr += (ch == "{") - (ch == "}")
            elif ch in "([":
                nest += 1
            elif ch in ")]":
                nest = max(nest - 1, 0)
            elif nest:
                pass
            elif ch == "{" and not opened and prev == ":":
                typebr = 1  # the { after a ':' on the signature opens the return type, not the body
            elif ch == "{":
                depth, opened = depth + 1, True
            elif ch == "}":
                depth -= 1
            elif ch == ";" and not opened:
                return None
            prev = ch
            if opened and depth == 0:
                return i + 1
        if not opened and not nest and not in_where and i >= start + 1:
            break  # no body opened on the signature's lines: a bodiless one, not the next definition's brace
    return None


def cmd_outline(args):
    from sampo import cli
    try:
        defs, total = outline(args.path)
    except OSError as e:
        raise cli.UsageError(f"can't read {args.path}: {e.strerror}")
    pattern = getattr(args, "grep", None)
    if pattern is not None:  # T-4923: the filter runs before the 400-row cap, so a definition past row 400 is still found
        try:
            rx = re.compile(pattern)
        except re.error as e:
            raise cli.UsageError(f"--grep: not a regular expression ({e})")
        defs = [d for d in defs if rx.search(d[3])]
    rows = [f"{a:>6}-{b:<6} {'  ' * d}{name}" for a, b, d, name in defs[:400]]
    if pattern is not None and not defs:
        text = f"{args.path}: {total} lines, no definition matches {pattern!r} (drop --grep to list them all)"
    else:
        text = (f"{args.path}: {total} lines, {len(defs)} definitions"
                + (f" match {pattern!r}" if pattern is not None else "") + " (Read a range with offset/limit)\n"
                + "\n".join(rows) + ("\n  …" if len(defs) > 400 else ""))
    cli.out(args, {"path": args.path, "lines": total, "grep": pattern,  # T-4923: null when the list is whole
                   "defs": [dict(zip(("start", "end", "depth", "name"), x)) for x in defs]},
              c.plain_lines(text))


_ADDED = c.lazy(r"(?m)^\+(?!\+\+)(.*)$")
_DEBUG = c.lazy(r"\b(breakpoint\(\)|pdb\.set_trace|ipdb|console\.log\(|debugger;|dbg!\(|var_dump\(|binding\.pry)")
# T-14037: a marker is a comment's (after its opener) or written TODO: / TODO(; a word in prose, such as a docstring's, is not one
_MARKER = c.lazy(r"(?:(?:#|//|/\*|--|<!--)\s*\b(TODO|FIXME|XXX|HACK)\b)|(?:\b(TODO)(?=[:(]))")


_SKIP = c.lazy(r"@(unittest\.skip|pytest\.mark\.(skip|xfail))|\bpytest\.skip\(|\b(xit|xdescribe|xtest)\(|"
               r"\.(skip|only)\(|\bt\.Skip\(|#\[ignore\]")
_ASSERT = c.lazy(r"\bassert|\bexpect\(|\.should\b|\bt\.(Error|Fatal)")


def _tampering(diff):
    """R3: weakened tests in the diff — assertions or test files removed, skips/only added."""
    found, cur, removed = [], "", collections.Counter()
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            cur = line.rsplit(" b/", 1)[-1]
        elif line.startswith("deleted file mode") and _TEST.search(cur):
            found.append(f"test file deleted: {cur}")
        elif _TEST.search(cur) and line.startswith("-") and not line.startswith("---") and _ASSERT.search(line):
            removed[cur] += 1
        elif _TEST.search(cur) and line.startswith("+") and not line.startswith("+++") and _SKIP.search(line):
            found.append(f"test skipped or narrowed in {cur}: {c.fit(line[1:].strip(), 80)}")
    added = collections.Counter()
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            cur = line.rsplit(" b/", 1)[-1]
        elif line.startswith("+") and not line.startswith("+++") and _ASSERT.search(line):
            added[cur] += 1
    found += [f"{n} assertion(s) removed from {f} ({added[f]} added)" for f, n in removed.items() if n > added[f]]
    return found


_REMOVED_DEF = c.lazy(r"^-(?:export\s+)?(?:async\s+)?(?:def|class|function|func|fn)\s+([A-Za-z]\w{2,})")


def _dangling(root, diff):
    """R3: public names the diff removed that the tree still mentions (a rename or delete left callers behind)."""
    removed = {m.group(1) for line in diff.splitlines() if (m := _REMOVED_DEF.match(line))}
    readded = {m.group(1) for line in diff.splitlines() if line.startswith("+")
               and (m := _REMOVED_DEF.match("-" + line[1:]))}
    found = []
    for name in sorted(removed - readded)[:10]:
        users = _git(root, "grep", "--untracked", "-l", "-w", "-I", "-e", name).splitlines()
        if users:
            found.append(f"removed {name} is still named in {c.joinmore(users, 4)}")
    return found


_GENERATED_PATH = c.lazy(r"(^|/)(vendor|node_modules|third_party|dist|__generated__|generated)/|\.min\.(js|css)$|"
                         r"_pb2(_grpc)?\.py$|\.pb\.go$|\.generated\.\w+$|(^|/)(package-lock\.json|yarn\.lock)$")
_GENERATED_HEAD = c.lazy(r"DO NOT EDIT|@generated|auto-?generated|generated by", re.I)


def is_generated(path):
    """R4: a file a tool writes (vendored, built, generated): hand edits get overwritten or drift from the source."""
    if _GENERATED_PATH.search(path.replace(os.sep, "/")):
        return True
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = "".join(next(f, "") for _ in range(5))
    except OSError:
        return False
    return bool(_GENERATED_HEAD.search(head))


def _inline_test_edits(diff):
    """T-1425: {file: new-side line numbers the diff adds, changes or removes at} for each file the diff touches."""
    edits, cur, new_no = {}, "", 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else line[4:]
            continue
        if line.startswith("--- "):
            continue
        hunk = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)", line)
        if hunk:
            new_no = int(hunk.group(1))
            continue
        if line.startswith("+"):
            edits.setdefault(cur, set()).add(new_no)
            new_no += 1
        elif line.startswith("-"):
            edits.setdefault(cur, set()).add(new_no)
        elif line.startswith(" "):
            new_no += 1
    return edits


def _rust_test_lines(text):
    """T-1425: the 1-based lines of a Rust file inside a #[cfg(test)] item or a #[test] or #[tokio::test] function, its
    braces counted from the attribute on (an item with no body, such as `mod tests;`, is its own line)."""
    lines, spans, i = text.split("\n"), set(), 0  # as git counts them
    marked = {text.count("\n", 0, m.end(1)) for m in re.finditer(rf"(?m)^([ \t]*)(?:{c.RUST_CFG_TEST}|{c.RUST_TEST})", text)}
    while i < len(lines):
        if i not in marked:
            i += 1
            continue
        depth, opened, j = 0, False, i
        while j < len(lines):
            code = lines[j].split("//")[0]
            if not opened and ";" in code and "{" not in code:
                break
            depth += code.count("{") - code.count("}")
            opened = opened or "{" in code
            if opened and depth <= 0:
                break
            j += 1
        spans.update(range(i + 1, j + 2))
        i = j + 1
    return spans


AUDIT_RUNS = 40  # T-5664: card runs one audit may make (changed files x opted-in cards, capped)
AUDIT_ROWS = 5  # findings one card reports for one file


def card_findings(root, files):
    """T-5664: findings from read cards that opt in with "audit": {"list": KEY, "message": FIELD} in their card.json.
    Each runs only on the changed files its path input accepts; every row of its facts list KEY (with a line) is one
    line: "CARD FILE:LINE message". A card that didn't run or left no list adds nothing. Cards without the opt-in never
    run here, so an audit's output stays what its cards promise."""
    from sampo import callcards
    opted = {n: cd for n, cd in callcards.cards(root)[0].items()
             if cd.get("read") and isinstance(cd.get("audit"), dict) and cd["audit"].get("list")}
    out, runs = [], 0
    for name in sorted(opted):
        spec, inputs = opted[name]["audit"], opted[name].get("inputs") or {}
        path_in = (inputs.get("properties") or {}).get("path") or {}
        if set(inputs.get("required") or ()) - {"path"} or not path_in:
            continue
        pattern = re.compile(path_in.get("pattern") or ".*")
        for f in files:
            if runs >= AUDIT_RUNS or not pattern.search(f) or not os.path.isfile(os.path.join(root, f)):
                continue
            runs += 1
            res = callcards.call(name, {"path": f}, root)
            rows = (res.get("facts") or {}).get(spec["list"]) if res.get("status") == "facts" else None
            for row in (rows or [])[:AUDIT_ROWS]:
                if isinstance(row, dict) and isinstance(row.get("line"), int):
                    msg = str(row.get(spec.get("message") or "message") or "").strip()
                    out.append(f"{name} {f}:{row['line']} {c.fit(msg, 120)}".rstrip())
    return out


def pre_audit(root, diff, files, m=None):
    """Mechanical findings from a task's diff (T-0068), so the reviewer spends its reading on judgement: debug
    leftovers, conflict markers, new TODOs, secret-looking values, changed source with no test changed, big files,
    security-sensitive code."""
    found = []
    cur = ""
    for line in diff.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else line[4:]
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        added = line[1:]
        if _DEBUG.search(added):
            found.append(f"debug leftover in {cur}: {c.fit(added.strip(), 100)}")
        if re.match(r"^(<<<<<<<|>>>>>>>)( |$)|^=======$", added):
            found.append(f"conflict marker in {cur}")
        mark = _MARKER.search(added)
        if mark:
            found.append(f"new {mark.group(1) or mark.group(2)} in {cur}: {c.fit(added.strip(), 100)}")
        if c.redact(added) != added:
            found.append(f"secret-looking value added in {cur}")
    code = [f for f in files if _CODE.search(f) and not _TEST.search(f)]
    if code and not any(_TEST.search(f) for f in files):
        # T-1425: a Rust file whose changed lines sit inside its own inline test is tested by that change
        edits = _inline_test_edits(diff)
        bare = []
        for f in code:
            try:
                with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                    tested = bool(edits.get(f, set()) & _rust_test_lines(fh.read())) if f.endswith(".rs") else False
            except OSError:
                tested = False
            if not tested:
                bare.append(f)
        if bare:
            found.append(f"source changed with no test changed: {c.joinmore(bare, 6)}")
    for f in files:
        try:
            if os.path.getsize(os.path.join(root, f)) > 200_000:
                found.append(f"large file in the change: {f} ({os.path.getsize(os.path.join(root, f)) // 1024} KB)")
        except OSError:
            pass
    found += _tampering(diff) + _dangling(root, diff)
    found += card_findings(root, files)  # T-5664: opted-in read cards, on the changed files only
    if m and m.get("pairs"):  # R2: files that nearly always change together, one of them left out
        changed = set(files)
        for f in sorted(changed):
            missing = [b for b in m["pairs"].get(f, []) if b not in changed]
            if missing:
                found.append(f"{f} usually changes with {', '.join(missing)} (git history); check it needs no edit")
    found += [f"hotspot: {f} has {m['fixy'][f]} fix/revert commits in 180 days (git history); read its edges twice"
              for f in files if f in (m or {}).get("fixy", ())][:5]
    found += [f"generated or vendored file edited: {f} (change its source or generator instead)" for f in files
              if is_generated(os.path.join(root, f))][:5]
    risky = c.sensitive(files, diff)
    if risky:
        found.append(f"security-sensitive: {', '.join(risky)} (adversary lens required)")
    return list(dict.fromkeys(found))[:30]


class ChangeReadError(c.PolicyError):
    """A gate could not establish the complete set of changed paths."""


def changed(root, base):
    """Files changed since base (a commit, or a task's snapshot of the working files: T-0078), committed or not,
    untracked included, relative to root."""
    # T-2268: --no-renames, or a moved file lists only its new name and the old one's deletion is left uncommitted
    names = c.task_diff(root, base, "--name-only", "--no-renames", "-z")
    if names is not None:
        paths = c.git_paths(names)
        if paths is None:
            raise ChangeReadError("git returned an unreadable changed path. Check the file names and retry.")
        return sorted(set(paths))
    # T-6079: a fallback needs both halves. A failed command supplies no evidence of an empty change.
    tracked = c.git_paths(_git(root, "diff", "--name-only", "--no-renames", "-z", base, fail=None))
    untracked = c.git_paths(_git(root, "ls-files", "--others", "--exclude-standard", "-z", fail=None))
    if tracked is None or untracked is None:
        raise ChangeReadError("git could not list all tracked and untracked changes. Check the task base and retry.")
    return sorted(set(tracked) | set(untracked))


def cmd_why(args):
    """fm why FILE[:LINE] (R2): the commits behind a line (or a file's last five), the Sampo tasks they name, and
    each task's title, outcome and lesson — why the code is the way it is, without reading history by hand."""
    from sampo import cli
    p = cli.resolve(args)
    path, _, line = args.target.rpartition(":")
    if not line.isdigit():
        path, line = args.target, ""
    rel = os.path.relpath(os.path.abspath(path), p.root) if os.path.exists(path) else path
    if line:
        blame = _git(p.root, "blame", "-L", f"{line},{line}", "--porcelain", "--", rel)
        shas = [blame.split()[0]] if blame.strip() and not blame.startswith("0" * 40) else []
    else:
        shas = _git(p.root, "log", "-n", "5", "--format=%H", "--", rel).split()
    briefs = {b.id: b for b in c.load_briefs(p, include_archive=True)}
    rows, lines = [], []
    for sha in shas:
        msg = _git(p.root, "log", "-1", "--format=%h %as %s%n%b", sha).strip()
        if not msg:
            continue
        ids = list(dict.fromkeys(re.findall(r"\bT-\d{4,}\b", msg)))
        rows.append({"commit": msg.split()[0], "subject": msg.splitlines()[0], "tasks": ids})
        lines.append(c.fit(msg.splitlines()[0], 160))
        for tid in ids:
            b = briefs.get(tid)
            if b:
                from sampo import lessonscore  # T-14996: a 'none:' placeholder is no lesson
                lesson = next(iter(lessonscore.lesson_lines(b)), "")
                lines.append(c.fit(f"  {tid} [{b.type} {b.tier}, {b.status}] {b.title}"
                                   + (f" — lesson: {lesson}" if lesson else ""), 220))
                asked = " ".join(x.lstrip("> ").strip() for x in b.section("Raw request").splitlines() if x.strip())
                if asked and asked.lower().rstrip(".") != b.title.lower().rstrip("."):  # T-0889: the user's own words
                    lines.append(c.fit(f"    asked: \"{asked}\"", 240))
    cli.out(args, {"path": rel, "line": int(line) if line else None, "commits": rows},
              c.plain_lines("\n".join(lines)) if lines else f"No commits found for {rel}{':' + line if line else ''} "
                                                            f"(uncommitted, or not in git).")
