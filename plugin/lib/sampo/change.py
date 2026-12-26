"""T-0713 (Frontier 13, first slice): intent and change skills.
fm spec: a one-line wish becomes a red, executable spec — one tool-less child proposes assertions about a module, only
safe ones are kept (comparisons over calls into that module and literals), written as a unittest file and run once.
fm rewrite: a mechanical rename as one rule — Python by tokens (strings and comments are left alone), other code by
whole word — with every leftover named (strings, comments, case and separator variants); --convert hands the leftover
lines to a cheap child and keeps only the lines that lose the old name."""
import ast
import fnmatch
import io
import os
import re
import shlex
import tokenize

from sampo import core as c

SAFE_CALLS = {"len", "abs", "round", "sorted", "list", "dict", "set", "tuple", "str", "int", "float", "bool", "sum",
              "min", "max", "isinstance", "repr", "range"}
SAFE_NODES = (ast.Expression, ast.Compare, ast.Call, ast.Name, ast.Attribute, ast.Constant, ast.List, ast.Tuple,
              ast.Dict, ast.Set, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Subscript, ast.Slice, ast.keyword, ast.Load,
              ast.operator, ast.unaryop, ast.boolop, ast.cmpop, ast.IfExp)
SPEC_SYSTEM = ("You turn a one-line wish into concrete, executable examples. Output only lines of the form "
               "`assert <expression>`, one per line, nothing else.")
CONVERT_SYSTEM = ("You rewrite source lines for a rename. Return each numbered line as `N: <rewritten line>`, keeping "
                  "everything else on the line exactly as it was. Output nothing else.")


# ---------------------------------------------------------------- fm spec

def safe(line, module):
    """The assert line when it only compares calls into module and literals, else None."""
    if not line.startswith("assert "):
        return None
    try:
        tree = ast.parse(line[len("assert "):].split("  #")[0], mode="eval")
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if not isinstance(node, SAFE_NODES):
            return None
        if isinstance(node, ast.Name) and node.id not in SAFE_CALLS | {module, "True", "False", "None"}:
            return None
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            return None
    return "assert " + ast.unparse(tree.body)


_EX_CALL = r"((?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*\((?:[^()]|\([^()]*\))*\))"
_EX_VALUE = r"""(-?\d+(?:\.\d+)?|'[^']*'|"[^"]*"|True|False|None|\[[^\]]*\]|\{[^}]*\})"""
_EXAMPLE = re.compile(_EX_CALL + r"\s*(?:->|=>|==|\breturns?\b|\bshould (?:be|return|equal|give)\b|\bgives?\b)\s*"
                      + _EX_VALUE)


def examples(wish, module):
    """T-0897: the examples the user already wrote (f(2) -> 4, f(2) should return 4, m.f(2) == 4) as safe assertions on
    module, in the wish's order."""
    out = []
    for call, value in _EXAMPLE.findall(wish):
        call = call if call.startswith(module + ".") else f"{module}.{call}"
        if (s := safe(f"assert {call} == {value}", module.split(".")[0])) and s not in out:
            out.append(s)
    return out


def cmd_spec(args):
    from sampo import cli
    from sampo import ideas
    p = cli.resolve(args)
    if not re.fullmatch(r"[A-Za-z_][\w.]*", args.module) or any(x.startswith("_") for x in args.module.split(".")):
        raise cli.UsageError("--module takes an importable module name, e.g. calc or app.billing")
    own = examples(args.wish, args.module)
    prompt = (f"Wish: {args.wish}\nModule under test: `{args.module}` (already imported as `{args.module}`).\n"
              f"Write 3 to 8 assertions with concrete inputs and expected outputs that will hold once the wish is done. "
              f"Call only functions of `{args.module}` and literals." + (
                  "\nThe user's own examples, already kept (agree with them; add others):\n" + "\n".join(own) if own else ""))
    try:
        text = ideas.run_child("spec", SPEC_SYSTEM, prompt, args.model, args.timeout, project=p.slug)
    except ValueError as e:
        if not own:
            raise cli.UsageError(str(e))
        text = ""  # the user's examples are a spec on their own
    lines = [x.strip().strip("`") for x in text.splitlines() if x.strip()]
    theirs = [s for x in lines if (s := safe(x, args.module.split(".")[0]))]
    kept = own + [s for s in dict.fromkeys(theirs) if s not in own]
    dropped = len([x for x in lines if x.startswith(("assert", "import", "from"))]) - len(theirs)
    if not kept:
        raise cli.UsageError(f"no safe assertion came back ({c.fit(c.plain(text), 160)})")
    slug = re.sub(r"[^a-z0-9]+", "_", args.wish.lower()).strip("_")[:40] or "wish"
    out = args.out or os.path.join("tests" if os.path.isdir(os.path.join(p.root, "tests")) else "", f"test_spec_{slug}.py")
    body = (f"\"\"\"Spec from the wish: {c.plain(args.wish)[:200]} (fm spec; red until it's done).\"\"\"\n"
            f"import unittest\n\nimport {args.module}\n\n\nclass Spec(unittest.TestCase):\n"
            + "".join(f"    def test_{i}(self):\n        {s}\n\n" for i, s in enumerate(kept, 1))
            + "\nif __name__ == \"__main__\":\n    unittest.main()\n")
    path = os.path.join(p.root, out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, body)
    code, output = c.run_command(p.root, f"PYTHONPATH=. python3 {shlex.quote(out)}", 120)
    state = (f"red ({c.run_result(code, output)}): it fails until the wish is done" if code else
             "already green: the wish may be done already, or the examples don't test it")
    return cli.out(args, {"path": out, "assertions": kept, "dropped": dropped, "red": bool(code)},
                     f"{out}: {len(kept)} assertion(s) kept" + (f", {dropped} dropped as unsafe" if dropped else "")
                     + f"; {state}\n" + "\n".join(f"  {s}" for s in kept))


# ---------------------------------------------------------------- fm rewrite

def _words(name):
    return [w.lower() for w in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", name)]


def variants(name):
    """The spellings of the same words: snake, Pascal, camel, SCREAMING and kebab."""
    w = _words(name)
    if not w:
        return {name}
    return {name, "_".join(w), "".join(x.title() for x in w), w[0] + "".join(x.title() for x in w[1:]),
            "_".join(w).upper(), "-".join(w)}


def _spell_like(old_variant, old, new):
    """new spelled the way old_variant spells old."""
    for f in (lambda w: "_".join(w), lambda w: "".join(x.title() for x in w), lambda w: w[0] + "".join(
            x.title() for x in w[1:]), lambda w: "_".join(w).upper(), lambda w: "-".join(w)):
        if f(_words(old)) == old_variant:
            return f(_words(new))
    return new


def _py_rename(text, old, new):
    """(text with NAME tokens old → new, count); strings and comments untouched."""
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(text).readline)
                if t.type == tokenize.NAME and t.string == old]
    except (tokenize.TokenError, SyntaxError, IndentationError):
        return text, 0
    lines = text.splitlines(keepends=True)
    for t in sorted(toks, key=lambda t: t.start, reverse=True):
        r, col = t.start
        lines[r - 1] = lines[r - 1][:col] + new + lines[r - 1][col + len(old):]
    return "".join(lines), len(toks)


def _files(p, glob):
    names = c.git_paths(c._git(p.root, "ls-files", "-z", "-co", "--exclude-standard", timeout=60, fail=None))
    if names is None:  # decides which files a rename may rewrite: unreadable refuses, never "no files"
        raise c.PolicyError(f"{p.slug}: git could not list the files for this change. Retry.")
    return [f for f in names if (not glob or fnmatch.fnmatch(f, glob)) and os.path.isfile(os.path.join(p.root, f))
            and not f.startswith((*c.MIRROR_DIRS, ".git/"))]


def _residual_re(old):
    return re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(sorted(map(re.escape, variants(old)), key=len, reverse=True))
                      + r")(?![A-Za-z0-9_])")


def rewrite(p, old, new, glob=None):
    """{file: new text} for the files the rule changes, the number of code sites, and the residual sites
    [(file, line number, line)] in the result."""
    changed, sites, residual = {}, 0, []
    rx = _residual_re(old)
    for f in _files(p, glob):
        try:
            with open(os.path.join(p.root, f), encoding="utf-8") as fh:
                text = fh.read(2_000_000)
        except (OSError, UnicodeDecodeError):
            continue
        if not rx.search(text):
            continue
        if f.endswith(".py"):
            out, n = _py_rename(text, old, new)
        elif c.CODE.search(f):
            out, n = re.subn(rf"(?<![A-Za-z0-9_]){re.escape(old)}(?![A-Za-z0-9_])", new, text)
        else:
            out, n = text, 0
        if n:
            changed[f], sites = out, sites + n
        residual += [(f, i, ln) for i, ln in enumerate(out.splitlines(), 1) if rx.search(ln)]
    return changed, sites, residual


def convert(p, old, new, residual, model, timeout):
    """Residual lines rewritten by a cheap child; only lines that lose every spelling of old are kept: {file: text}."""
    from sampo import ideas
    rx = _residual_re(old)
    pairs = ", ".join(f"{v} → {_spell_like(v, old, new)}" for v in sorted(variants(old)))
    prompt = (f"RESIDUAL lines left by renaming {old} to {new} (spellings: {pairs}). Rewrite each so it uses the new "
              f"name wherever it means the old one.\n" + "\n".join(f"{i}: {ln}" for i, (_, _, ln) in
                                                                  enumerate(residual[:200], 1)))
    text = ideas.run_child("rewrite", CONVERT_SYSTEM, prompt, model, timeout, project=p.slug)
    fixes = {int(m.group(1)): m.group(2) for m in re.finditer(r"(?m)^(\d+): (.*)$", text)}
    files = {}
    for i, (f, n, ln) in enumerate(residual[:200], 1):
        line = fixes.get(i)
        if line is None or rx.search(line) or line == ln:
            continue
        if f not in files:
            with open(os.path.join(p.root, f), encoding="utf-8") as fh:
                files[f] = fh.read().splitlines(keepends=True)
        end = files[f][n - 1][len(files[f][n - 1].rstrip("\r\n")):]
        files[f][n - 1] = line + end
    return {f: "".join(ls) for f, ls in files.items()}


def lane_groups(files, k):
    """T-5667: (path, size) pairs split into at most k disjoint groups that together cover every file: the largest file
    goes to the lightest group so far. Sorted, so the same tree always splits the same way."""
    n = max(1, min(k, len(files)))
    groups, load = [[] for _ in range(n)], [0] * n
    for rel, size in sorted(files, key=lambda f: (-f[1], f[0])):
        i = load.index(min(load))
        groups[i].append(rel)
        load[i] += size
    return [sorted(g) for g in groups if g]


def _rewrite_lanes(p, args, changed):
    """T-5667: `--lanes K` files one task per group of the files to change, each with its files as scope, and writes
    nothing itself: each lane makes its group's edits. A dry run only names the groups."""
    from sampo import cli
    from sampo import eco
    sized = [(f, os.path.getsize(os.path.join(p.root, f)) if os.path.exists(os.path.join(p.root, f)) else 0)
             for f in sorted(changed)]
    groups = lane_groups(sized, args.lanes)
    ids = []
    if args.apply:
        for i, g in enumerate(groups, 1):
            text = (f"Rename {args.old} to {args.new} in these files only ({i} of {len(groups)}): {', '.join(g)}. "
                    f"Make the same rename the whole-repo rewrite makes, and nothing outside these files.")
            b, _new = eco.capture_once(p, text, "FEATURE", "user", scope=tuple(g))
            if b is not None:  # T-5667: capture_once keeps a scope only for a discovered brief; the lanes stay apart by these
                with c.lock(p.dir):
                    fresh = c.find_brief(p, b.id) or b
                    fresh.meta["scope"] = list(g)
                    c.save_brief(p, fresh)
            ids.append(b.id if b else None)
    text = (f"{args.old} → {args.new}: {len(changed)} file(s) in {len(groups)} disjoint group(s)"
            + ("" if args.apply else " (dry run: --apply files one task per group)")
            + "".join(f"\n  group {i}: {', '.join(g)}" for i, g in enumerate(groups, 1))
            + (f"\n  filed: {', '.join(str(x) for x in ids)}" if ids else ""))
    return cli.out(args, {"groups": groups, "applied": bool(args.apply), "tasks": ids}, text)


def cmd_rewrite(args):
    from sampo import cli
    p = cli.resolve(args)
    if not re.fullmatch(r"[A-Za-z_]\w*", args.old) or not re.fullmatch(r"[A-Za-z_]\w*", args.new):
        raise cli.UsageError("fm rewrite takes identifiers: fm rewrite OLD NEW [--glob G] [--apply] [--convert]")
    if args.lanes > 1 and args.convert:  # T-5667: --lanes files tasks and writes nothing, so --convert would be ignored
        raise cli.UsageError("--convert and --lanes do not go together: --lanes files one task per group, and --convert "
                             "changes the files in this run; take one of them")
    changed, sites, residual = rewrite(p, args.old, args.new, args.glob)
    if args.lanes > 1 and changed:  # T-5667
        return _rewrite_lanes(p, args, changed)
    if args.apply:
        for f, text in changed.items():
            c.write_atomic(os.path.join(p.root, f), text)
        if args.convert and residual:
            try:
                fixed = convert(p, args.old, args.new, residual, args.model, args.timeout)
            except ValueError as e:
                raise cli.UsageError(f"the converter didn't run: {e}")
            for f, text in fixed.items():
                c.write_atomic(os.path.join(p.root, f), text)
            _, _, residual = rewrite(p, args.old, args.new, args.glob)
    text = (f"{args.old} → {args.new}: {sites} code site(s) in {len(changed)} file(s)"
            + ("" if args.apply else " (dry run: --apply writes them)")
            + f"; {len(residual)} residual site(s) the rule leaves (strings, comments, other spellings)"
            + (": --convert hands them to a cheap child" if residual and not args.convert else "")
            + "".join(f"\n  {f}:{n}: {c.fit(ln.strip(), 120)}" for f, n, ln in residual[:20])
            + (f"\n  … {len(residual) - 20} more" if len(residual) > 20 else ""))
    return cli.out(args, {"sites": sites, "files": sorted(changed), "applied": bool(args.apply),
                            "residual": [{"file": f, "line": n, "text": ln} for f, n, ln in residual]}, text)
