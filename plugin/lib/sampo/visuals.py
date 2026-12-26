"""T-5278. Place generated product and implementation figures without rewriting README prose."""
import json
import os
import re
import shlex
import sys

from sampo import core as c, readme as figures

START = "<!-- sampo-figures -->"
END = "<!-- /sampo-figures -->"
_MARK = re.compile(rb"<!--\s*/?sampo-figures\b", re.I)


def _region(lines):
    """Return marker indices and the first heading's final line. A marker must own its line."""
    marks = []
    fence = heading = None
    start = 0
    if lines and lines[0].removeprefix(b"\xef\xbb\xbf").strip() == b"---":
        for i in range(1, len(lines)):
            if lines[i].rstrip() in (b"---", b"..."):
                start = i + 1
                break
    previous = b""
    for i, line in enumerate(lines):
        body = line.rstrip(b"\r\n")
        if i == 0:
            body = body.removeprefix(b"\xef\xbb\xbf")
        if i < start:
            if _MARK.search(body):
                raise ValueError("sampo-figures marker inside README front matter")
            continue
        if _MARK.search(body):
            if fence:
                raise ValueError(f"sampo-figures marker inside a code fence at line {i + 1}")
            if body.strip() not in (START.encode(), END.encode()) or body.startswith((b"    ", b"\t")):
                raise ValueError(f"invalid sampo-figures marker at line {i + 1}: use {START} and {END} on separate lines")
            marks.append((i, body.strip()))
        run = re.match(rb" {0,3}(`{3,}|~{3,})(.*)", body)
        if fence:
            if run and run[1].startswith(fence) and not run[2].strip():
                fence = None
        elif run:
            fence = run[1]
        elif heading is None:
            if re.match(rb" {0,3}#{1,6}(?:[ \t]|$)", body) or (
                    previous and not previous.startswith((b"---", b"<!--", b"    ", b"\t"))
                    and re.fullmatch(rb" {0,3}(?:=+|-+)[ \t]*", body)):
                heading = i
        previous = b"" if fence or run or not body.strip() else body
    if marks and [mark for _, mark in marks] != [START.encode(), END.encode()]:
        raise ValueError("expected one ordered pair of sampo-figures markers")
    return [i for i, _ in marks], heading + 1 if heading is not None else start


def _snippets(items):
    product, diagrams = [], []
    for item in ([items] if isinstance(items, (str, dict)) else items):
        kind = item.get("kind") if isinstance(item, dict) else None
        text = item.get("snippet") if isinstance(item, dict) else item
        if not isinstance(text, str) or not text.strip():
            raise ValueError("each figure needs a nonempty snippet")
        if _MARK.search(text.encode()):
            raise ValueError("a snippet cannot contain a sampo-figures marker")
        if figures.private_hits(text):
            raise ValueError("a figure snippet contains private text")
        shot = kind in ("shot", "shots", "screen", "screenshot", "product") or (
            not kind and re.search(r"(?:^|/)screens/|\.(?:png|webp|jpe?g)\b", text, re.I))
        (product if shot else diagrams).append(text.strip().replace("\r\n", "\n"))
    return "\n\n".join(product + diagrams)


def place(readme, snippets):
    """Return True only when a product-first figure block was written. Preserve unrelated bytes."""
    with c.open_regular(readme) as f:
        before = os.fstat(f.fileno())
        raw = f.read()
    lines = raw.splitlines(keepends=True)
    marks, at = _region(lines)
    block = _snippets(snippets)
    if not block:
        return False
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    body = block.encode().replace(b"\n", nl)
    if marks:
        first, last = marks
        new = b"".join(lines[:first + 1]) + nl + body + nl * 2 + b"".join(lines[last:])
    else:
        left, right = b"".join(lines[:at]), b"".join(lines[at:])
        if left and not left.endswith(b"\n"):
            left += nl
        new = left + (nl if left else b"") + START.encode() + nl * 2 + body + nl * 2 + END.encode() + nl
        new += (nl if right and not right.startswith(nl) else b"") + right
    if new == raw:
        return False
    # Reject a malformed snippet that swallows the closing marker.
    _region(new.splitlines(keepends=True))
    current = os.stat(readme, follow_symlinks=False)
    if not os.path.samestat(before, current) or before.st_mtime_ns != current.st_mtime_ns:
        raise ValueError("README changed during placement")
    c.write_atomic(readme, new)
    return True


# T-4330: keep the same checks for every checkout, including this one.
GATES = ("readme", "budget", "pairs", "figure", "panel", "private", "foreign", "panel qa", "source")
_FOREIGN = re.compile(r"\b(?:sampo|foreman|T-\d+)\b", re.I)


def _inside(root, rel):
    """Reject linked output directories as well as linked files."""
    path = os.path.abspath(os.path.join(root, rel))
    if os.path.commonpath([root, path]) != root or os.path.realpath(path) != path:
        raise ValueError("expected a plain project path")
    return path


def _words(root, text, rel=None):
    if figures.private_hits(text):
        yield "private"
    # shots.json is a machine-readable recipe. Its command names the Sampo CLI itself.
    if rel == os.path.join(figures.SCREENS, figures.RECORD):
        return
    if os.path.basename(root).lower() not in ("sampo", "foreman") and _FOREIGN.search(text):
        yield "foreign"


def check(root, readme="README.md"):
    """Read existing assets only. Report a path and gate without repeating private figure contents."""
    from sampo import panels, panelqa, works
    root = os.path.realpath(root)
    faults = []

    def fail(rel, gate, why):
        if figures.private_hits(rel):
            rel = "(private path)"
        faults.append({"file": rel, "gate": gate, "problem": why})

    def inspect(rel):
        path = _inside(root, rel)
        ext = os.path.splitext(rel)[1].lower()
        size = os.path.getsize(path)
        if ext in figures.RASTER or ext == ".svg":
            cap = figures.SVG_KB if ext == ".svg" else figures.RASTER_KB
            if not size or size > cap * 1024:
                fail(rel, "budget", f"expected 1 to {cap * 1024} bytes")
                return
            pair = figures._PAIR.match(rel)
            if pair:
                other = "dark" if pair[2].lower() == "light" else "light"
                if not os.path.isfile(_inside(root, f"{pair[1]}-{other}{pair[3]}")):
                    fail(rel, "pairs", f"missing {other} variant")
            if ext != ".svg":
                return
        elif ext != ".json":
            return
        with c.open_regular(path) as fh:
            data = fh.read((2 << 20) + 1)
        if len(data) > 2 << 20:
            fail(rel, "budget", "spec exceeds 2 MiB")
            return
        text = data.decode("utf-8")
        for gate in _words(root, text, rel):
            fail(rel, gate, "remove identifying text")
        panel = rel.startswith(panels.OUT + os.sep)
        if ext == ".svg":
            for g in works.inspect(data, "figure")["gates"]:
                if g["ok"] is False:
                    fail(rel, "figure", g["gate"])
            if panel and panels.kit().check_svg(text):
                fail(rel, "panel", "panel SVG validation failed")
        elif panel:
            try:
                result = panelqa.check(panels.load(json.loads(text)))
            except (KeyError, TypeError, ValueError):
                fail(rel, "panel qa", "invalid panel spec")
            else:
                if result["count"]:
                    fail(rel, "panel qa", f"{result['count']} rendering faults")
        elif rel.startswith(figures.DIAGRAMS + os.sep):
            figures.load_spec(path)

    if not os.path.isdir(root):
        fail(".", "source", "missing project directory")
    elif os.path.lexists(os.path.join(root, readme)):
        try:
            path = _inside(root, readme)
            if not os.path.isfile(path):
                raise ValueError
            for f in figures.check(path, confined=root)["findings"]:
                fail(f["file"], "readme", f["problem"])
        except (OSError, ValueError):
            fail("README", "readme", "cannot read project README")
    try:
        assets = _inside(root, "docs/assets")
        def unreadable(err):
            fail("docs/assets", "source", "cannot read asset folder")
        for base, dirs, names in os.walk(assets, onerror=unreadable) if os.path.isdir(assets) else ():
            for name in sorted(dirs):
                if os.path.islink(os.path.join(base, name)):
                    fail(os.path.relpath(os.path.join(base, name), root), "source", "linked folder")
            for name in sorted(names):
                rel = os.path.relpath(os.path.join(base, name), root)
                try:
                    inspect(rel)
                except (OSError, ValueError, TypeError, KeyError):
                    fail(rel, "source", "invalid or unreadable asset")
    except ValueError:
        fail("docs/assets", "source", "linked asset folder")
    return {"gates": GATES, "faults": faults}


def _publish(root, rel, data, *, create=False):
    """Open each output folder by descriptor. Refuse linked targets and preserve existing identical bytes."""
    import stat
    _inside(root, rel)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(root, flags)
    try:
        *dirs, name = rel.split(os.sep)
        for folder in dirs:
            if folder in ("", ".", ".."):
                raise ValueError("invalid output folder")
            try:
                os.mkdir(folder, dir_fd=fd)
            except FileExistsError:
                pass
            child = os.open(folder, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        try:
            old = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        except FileNotFoundError:
            old = None
        if old is not None:
            with os.fdopen(old, "rb") as f:
                if not stat.S_ISREG(os.fstat(old).st_mode):
                    raise ValueError("not a regular output file")
                if f.read(len(data) + 1) == data:
                    return
        if create:
            tmp = ".visuals-" + os.urandom(12).hex()
            c.write_atomic(tmp, data, dirfd=fd)
            try:
                os.link(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
            finally:
                os.unlink(tmp, dir_fd=fd)
        else:
            c.write_atomic(name, data, dirfd=fd)
    finally:
        os.close(fd)


def own_project(root):
    """Whether root is the project of the folder this command runs in, and its user has trusted it in Claude Code: only there may
    a command nobody typed run. A clone, a dependency or another project is not."""
    from sampo import serve
    p = c.find_project(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), create=False)
    return bool(p) and os.path.realpath(p.root) == os.path.realpath(root) and bool(serve.trusted(p.root))


def make(root, cmd=None, url=None, shots=True, into=None, force=False):
    """T-5279. Stage generated figures, preserve hand specs, and check the published result."""
    import tempfile
    from sampo import panels
    root = os.path.realpath(root)
    if not os.path.isdir(root):
        raise ValueError("missing project directory")
    if into:
        doc = _inside(root, into)
        if not doc.lower().endswith(".md"):
            raise ValueError("expected a Markdown document")
        with c.open_regular(doc) as fh:
            _region(fh.read().splitlines(keepends=True))
    result = dict(figures=[], notes=[], faults=[])
    notes, faults = result["notes"], result["faults"]
    plan = figures.plan(root, local_only=True)
    drafts = figures.draft(root, write=False)
    planned = panels.plan(root, local_only=True)
    outputs = {}
    base = os.path.dirname(doc) if into else root

    def add(kind, paths, snippet, source):
        if list(_words(root, snippet)):
            raise ValueError("figure caption contains private or foreign text")
        result["figures"].append(dict(kind=kind, files=paths, snippet=snippet, source=source))

    with tempfile.TemporaryDirectory(prefix="sampo-figures-") as temp:
        for kind, folder, name, proposed in (
                ("diagram", figures.DIAGRAMS, "architecture", drafts["architecture"]),
                ("diagram", figures.DIAGRAMS, "flow", drafts["flow"]),
                ("panel", panels.OUT, "panels", planned["spec"] if planned["spec"]["panels"] else None)):
            rel = os.path.join(folder, name + ".json")
            current = _inside(root, rel)
            if os.path.exists(current) and (not force or not proposed):
                with c.open_regular(current) as fh:
                    raw = fh.read((2 << 20) + 1)
                if len(raw) > 2 << 20:
                    raise ValueError(f"{rel} is over 2 MiB")
            elif proposed:
                raw = (json.dumps(proposed, ensure_ascii=False, indent=2) + "\n").encode()
                outputs[rel] = raw
            else:
                notes.append(f"No linked parts to draw for {name}.")
                continue
            if list(_words(root, raw.decode())):
                raise ValueError(f"{rel} contains private or foreign text")
            stage = os.path.join(temp, name)
            os.mkdir(stage)
            spec = os.path.join(stage, name + ".json")
            c.write_atomic(spec, raw)
            render = panels.render if kind == "panel" else figures.diagram
            draw = render(root, spec, out=stage)
            if draw["failed"]:
                faults.append(dict(file=rel, gate="figure", problem="rendering failed validation"))
                continue
            pairs = []
            for path in draw["files"]:
                dst = os.path.join(folder, os.path.basename(path))
                if dst in outputs:
                    raise ValueError("duplicate figure name")
                with c.open_regular(path) as fh:
                    outputs[dst] = fh.read()
                pairs.append(dst)
            for i, snippet in enumerate(draw["snippets"] if kind == "panel" else [draw["snippet"]]):
                snippet = snippet.replace(os.path.relpath(stage, root) + "/", os.path.relpath(os.path.dirname(current), base) + "/")
                add(kind, pairs[2*i:2*i+2], snippet, draw["source"])

        screen = _inside(root, figures.SCREENS)
        pngs = sorted(f for f in os.listdir(screen) if f.endswith(".png")) if os.path.isdir(screen) else []
        want = shots and (force or not pngs)
        found = plan["start"] if want and not cmd and not url else None
        left = None  # why a command found in the project's files is only named, not run (T-5279 review)
        if found and not own_project(root):
            left = "it was not started, as this folder is not the trusted project you are in"
        elif found and not figures.stays_in_its_group(root, found):
            left = "it was not started, as its script may start something that keeps running after the shots"
        if left:
            notes.append(f"No screenshots. A start command was found ({found}); {left}. To take them: "
                         f"sampo visuals {shlex.quote(root)} --cmd {shlex.quote(found)}")
        elif want and (cmd or url or found):
            stage = os.path.join(temp, "screens")
            os.mkdir(stage)
            why = "it did not show every page"
            if found:  # named before it runs; readme.App puts it before the guard, as it does a typed --cmd
                print(f"sampo visuals: starting `{found}` in {root} for the screenshots (--no-shots leaves it out)",
                      file=sys.stderr, flush=True)
            try:
                got = figures.shots(root, cmd=cmd or found, url=url, out=stage, routes=plan["pages"][:6] or ["/"],
                                    found=bool(found))
            except (OSError, RuntimeError, c.PolicyError) as e:
                if not found:
                    raise
                got = dict(refused=[], failed=[found], shots=[])
                if isinstance(e, figures.FoundApp):
                    why = str(e)
                elif isinstance(e, c.PolicyError):
                    why = "Sampo's guard refused it"
            bad = got["refused"] or got["failed"] or not got["shots"]
            if bad and found:  # nobody asked for this command: the drawings stand without its pictures
                notes.append(f"No screenshots from the start command found here ({found}): {why}. For more: "
                             f"sampo readme shots --cmd {shlex.quote(found)}")
            elif bad:
                faults.append(dict(file=figures.SCREENS, gate="shots", problem="capture refused or failed"))
            else:
                pngs = sorted(os.path.basename(f) for f in got["shots"])
                for name in pngs + ([figures.RECORD] if os.path.isfile(os.path.join(stage, figures.RECORD)) else []):
                    with c.open_regular(os.path.join(stage, name)) as fh:
                        outputs[os.path.join(figures.SCREENS, name)] = fh.read()
        elif shots and not pngs:
            notes.append("No start command found. Use --cmd or --url to capture screenshots.")
        for name in pngs:
            if not re.fullmatch(r"[\w.-]+\.png", name) or name.endswith("-dark.png"):
                continue
            names = [name]
            if name.endswith("-light.png") and name.removesuffix("-light.png") + "-dark.png" in pngs:
                names.insert(0, name.removesuffix("-light.png") + "-dark.png")
            paths = [os.path.join(figures.SCREENS, s) for s in names]
            urls = [os.path.relpath(_inside(root, s), base) for s in paths]
            add("product", paths, figures.picture(urls[0] if len(urls) == 2 else None, urls[-1],
                                                  name[:-4].removesuffix("-light").replace("-", " ")), "screenshot")
    result["figures"].sort(key=lambda item: item["kind"] != "product")
    for rel, raw in outputs.items():
        _inside(root, rel)
        if rel.endswith((".json", ".svg")):
            for gate in _words(root, raw.decode(), rel):
                faults.append(dict(file=rel, gate=gate, problem="remove identifying text"))
    if not faults:
        for rel, raw in outputs.items():
            _publish(root, rel, raw, create=not force and rel.endswith(".json"))
        if into:
            place(doc, result["figures"])
    faults.extend(check(root, into or "README.md")["faults"])
    return result


def cmd_visuals(args):
    from sampo import cli
    words = list(args.words)
    mode = words.pop(0) if words[:1] in (["check"], ["make"]) else "make"
    if len(words) > 1 or (mode == "check" and (args.force or args.cmd or args.url or args.no_shots)):
        raise cli.UsageError("sampo visuals [make|check] [ROOT] [--into README.md]")
    root = words[0] if words else figures.repo_root()
    try:
        got = check(root, args.into or "README.md") if mode == "check" else make(
            root, args.cmd, args.url, not args.no_shots, args.into, args.force)
    except (OSError, ValueError, RuntimeError, c.PrivateTermsUnreadable) as e:
        got = dict(faults=[dict(file="project", gate="visuals", problem=type(e).__name__)])
    lines = list(got.get("notes", []))
    if not args.into:
        lines.extend(item["snippet"] for item in got.get("figures", []))
    lines.extend(f"{f['file']} [{f['gate']}] {f['problem']}" for f in got["faults"])
    cli.out(args, got, "\n".join(lines) or "Visual checks passed.")
    if got["faults"]:
        raise SystemExit(1)
