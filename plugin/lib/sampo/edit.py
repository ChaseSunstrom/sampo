"""fm edit and fm sub (T-1089): change many spots in one call instead of one Edit (and its Read) per spot.

fm edit takes a batch of exact replacements on stdin, as JSON ([{"file", "old", "new", "all"?}]) or blocks:

    @@ path/to/file.py [all]
    <<<
    old text
    ===
    new text
    >>>

and applies them all or none: every old text must be there (once, unless all), every file inside the active task's
scope (a scope may name a file of a sibling repo outside the project by its ../ path, T-3763), and every file one the
guard would let an Edit write (Sampo core, state, settings stay the guard's call).
fm sub PATTERN REPL --glob G is a regex codemod: a per-file count first, --apply to write, --max to cap the files."""
import copy
import glob
import io
import json
import os
import re
import tempfile

from sampo import core as c

BLOCK = re.compile(r"^(?:@@ (.+?)(?: (all))?\n)?<<<\n(.*?)\n===\n(?:(.*?)\n)?>>>$", re.S | re.M)  # T-1213: === then >>> deletes


def parse_spec(text):
    """[(file, old, new, all)] from JSON or blocks; ValueError on anything else."""
    t = text.strip()
    if t.startswith("["):
        items = json.loads(t)
        out = []
        for i, x in enumerate(items):
            if not isinstance(x, dict) or not all(isinstance(x.get(k), str) for k in ("file", "old", "new")):
                raise ValueError(f"entry {i + 1}: needs file, old and new as text")
            out.append((x["file"], x["old"], x["new"], bool(x.get("all"))))
        return out
    out, head = [], None
    for m in BLOCK.finditer(t):  # T-1191: blocks after an @@ header belong to it until the next header
        if m.group(1):
            head = (m.group(1).strip(), bool(m.group(2)))
        if head is None:
            raise ValueError("a <<< block comes before any @@ file header: name the file first")
        out.append((head[0], m.group(3), m.group(4) or "", head[1]))
    if not out:
        raise ValueError("no edits: give JSON ([{\"file\", \"old\", \"new\"}]) or @@ file / <<< old / === new / >>> blocks")
    opened = len(re.findall(r"(?m)^<<<$", t))
    if opened != len(out):  # review: a block with a typo was skipped and the rest applied
        raise ValueError(f"{opened} <<< block(s) but {len(out)} complete: every block needs <<<, === and >>> on lines "
                         "of their own (an old text with a line that is exactly === goes in the JSON form)")
    return out


def _task(p):
    b = c.active_brief(c.load_briefs(p), p.lane)
    if not b:
        raise c.PolicyError("no task in focus: fm edit and fm sub --apply change files for the active task only "
                            "(fm task new … --focus, or fm focus ID)")
    return b


# T-8275: folders and files of a sibling repo that run code later (git hooks, CI): never a file fm edit writes
_NO_SIBLING_WRITE = {".git", ".githooks", ".github", ".husky", ".circleci", ".gitlab"}
_NO_SIBLING_FILES = {".gitlab-ci.yml", ".pre-commit-config.yaml", "Jenkinsfile"}


def _folds_case(folder):
    """T-14001: whether the file system under folder ignores case: its swapped-case name is the same folder."""
    swapped = folder.swapcase()
    try:
        return swapped != folder and os.path.isdir(folder) and os.path.samefile(folder, swapped)
    except OSError:
        return False


def _names_outside(rel, scope, folds=False):
    """T-3763: does a scope entry name the sibling-repo file rel (a ../ path)? Only a concrete ../repo/... entry does:
    `..`, `../*/app.py` or `../**` name no repo, and a bare `..` would otherwise match every ../ path as a subtree.
    folds (T-14001): on a file system that ignores case, a scope entry differing only by case names the same file."""
    parts = [x.lower() for x in rel.split("/")]  # T-8275: case-insensitive file systems: .GIT is .git
    if _NO_SIBLING_WRITE.intersection(parts) or parts[-1] in _NO_SIBLING_FILES:  # T-8275: a sibling repo's git folder,
        return False  # hooks and CI config run code later (T-8275 review): a scope naming one names no writable file
    for s in scope:
        pat = s.strip().rstrip("/")
        head = pat[3:].split("/", 1)[0] if pat.startswith("../") else ""
        if not head or head == ".." or any(ch in head for ch in "*?["):
            continue
        if (c.glob_match(rel.lower(), pat.lower()) if folds else c.glob_match(rel, pat)):
            return True
    return False


def _scope_of(p):
    """The active task's scope globs, or [] when no task is in focus (fm sub's preview then names no sibling file)."""
    try:
        return list(_task(p).meta.get("scope") or [])
    except c.PolicyError:
        return []


def _check(p, b, paths):
    """Why each path can't be written, or []: outside the task's scope, or refused by the guard as an Edit would be."""
    import fmguard
    home = os.path.expanduser("~")
    meta = c.read_meta(p)
    ctx = fmguard.Ctx(cwd=p.root, project_root=fmguard.project_root_for(p.root, home), home=home,
                      foreman_home=c.foreman_home(), state_dir=c.state_dir(), state_fallbacks=c.state_fallbacks(),
                      allow=c.consent_allow(b), task_id=b.id, standing=c.consent_standing(meta),
                      trusted=bool(c.trusted()), confine=c.builder_confine(p, b))  # the hook's rule: a builder's writes stay in its worktree
    scope = list(b.meta.get("scope") or [])
    root = os.path.realpath(p.root)
    folds, why = _folds_case(root), []  # T-14001: a case-insensitive file system names a sibling repo whatever its case
    for path in paths:
        rel = os.path.relpath(os.path.realpath(path), root).replace(os.sep, "/")  # T-8275: the resolved path, so a link can't hide its target
        named = rel.startswith("../") and _names_outside(rel, scope, folds)  # T-3763: a sibling repo the scope names
        if rel.startswith("../") and not named:
            why.append(f"{rel}: outside the project and outside {b.id}'s scope ({c.joinmore(scope, 4) or 'empty'}); "
                       f"name the file in the scope to write it")
            continue
        if scope and not c.in_scope(b, rel):  # review: scope entries are globs; T-6299: and the task's own test modules
            why.append(f"{rel}: outside {b.id}'s scope ({c.joinmore(scope, 4)}); widen it with fm task set {b.id} "
                       f"scope=… or use the Edit tool")
            continue
        cx = ctx
        if named:  # T-8275: a sibling file the scope names is the task's own write, confined to that repo, not the lane's worktree
            sib = os.path.realpath(os.path.join(root, *rel.split("/")[:2]))  # not a list: a repo's two-part root
            cx = copy.copy(ctx)
            cx.confine = cx.confine_real = (sib, sib)
        blk = fmguard.check("Write", {"file_path": path}, cx)
        if blk:
            why.append(f"{rel}: {fmguard.message(blk, ctx)}")
            continue
        # review: the user's own fm rules on paths apply as they do to an Edit (the bash rule only sees the command)
        hits = [h for h in c.rule_hits(p, "path", path) if h[1].get("action") == "block" or h[2]]
        if hits:
            r = hits[0][1]
            why.append(f"{rel}: the user's rule {r.get('pattern')!r} blocks it" + (f" ({r['why']})" if r.get("why") else ""))
    return why


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:  # review: CRLF stays CRLF
        return f.read()


def _write(changed, before, *, create=False):
    """Stage before publishing. Restore only unchanged edits. Series additions require explicit creation and None."""
    pending, published = set(), {}

    def stage(path, text, mode):
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".fmedit-")
        pending.add(tmp)
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.chmod(tmp, mode)
        return tmp

    def stamp(path):
        import stat
        s = os.lstat(path)
        if not stat.S_ISREG(s.st_mode) or os.path.realpath(path) != path:
            raise OSError(f"{path} is no longer a regular file at the reviewed path")
        return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_mode

    try:
        staged = {}
        for path, text in changed.items():
            if create and before[path] is None:
                if os.path.lexists(path) or os.path.realpath(path) != path:
                    raise OSError(f"{path} is no longer available")
                staged[path] = (None, stage(path, text, 0o600))
                continue
            original = stamp(path)
            if _read(path) != before[path]:
                raise OSError(f"{path} changed since it was read")
            staged[path] = (original, stage(path, text, original[-1] & 0o7777))
        for path, (original, tmp) in staged.items():
            ours = stamp(tmp)
            if original is None:
                # Publish complete bytes exclusively. A concurrent creation can never be replaced.
                if os.path.realpath(path) != path:
                    raise OSError(f"{path} changed during staging")
                os.link(tmp, path)
            else:
                if stamp(path) != original:
                    raise OSError(f"{path} changed during staging")
                os.replace(tmp, path)
                pending.discard(tmp)
            published[path] = ours
            drop_bytecode(path)
    except BaseException as exc:
        uncertain = []
        for path, ours in reversed(published.items()):
            try:
                if stamp(path) != ours or _read(path) != changed[path]:
                    uncertain.append(path)
                    continue
                if create and before[path] is None:
                    # Never unlink a concurrent replacement on rollback. Leave this partial
                    # publication to the same pending series, which can verify and resume it.
                    uncertain.append(path)
                    continue
                tmp = stage(path, before[path], ours[-1] & 0o7777)
                if stamp(path) != ours:
                    uncertain.append(path)
                    continue
                os.replace(tmp, path)
                pending.discard(tmp)
                drop_bytecode(path)
            except (OSError, UnicodeError):
                uncertain.append(path)
        if uncertain:
            raise c.PolicyError("batch interrupted, inspect files that could not be restored: "
                                + c.joinmore(uncertain, 5)) from exc
        raise
    finally:
        for tmp in pending:
            try:
                os.unlink(tmp)
            except OSError:
                pass


def drop_bytecode(path):
    """T-4206: Python runs a .pyc whose recorded source mtime (whole seconds) and size still match, so a same-size
    edit inside the second the file was last written would run the old code (a fixed test read red, one run in three).
    The written file's cached bytecode goes with the write; Python compiles it again."""
    if not path.endswith(".py"):
        return
    import glob
    cache = os.path.join(glob.escape(os.path.dirname(path)), "__pycache__", glob.escape(os.path.basename(path)[:-3]))
    for pyc in glob.glob(cache + ".*.pyc"):
        try:
            os.unlink(pyc)
        except OSError:
            pass


def _definition(tree, name):
    """Find a unique top-level or qualified definition without executing the module."""
    import ast
    node = tree
    for part in name.split("."):
        hits = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and n.name == part]
        if not hits:
            raise ValueError(f"no function or class {name!r} at the requested level")
        if len(hits) > 1:
            raise ValueError(f"ambiguous definition {name!r}")
        node = hits[0]
    return node


def _snippet(new):
    import ast
    import textwrap
    block = textwrap.dedent(new.replace("\r\n", "\n")).strip("\n") + "\n"
    body = ast.parse(block).body
    if len(body) != 1 or not isinstance(body[0], (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        raise ValueError("supply exactly one Python function or class")
    return block, body[0]


def _newline(text):
    if "\r" in text and "\n" not in text:
        return "\r"
    return "\r\n" if text.count("\r\n") * 2 > text.count("\n") else "\n"


def replace_fn(text, name, new):
    """Replace one definition including its decorators. Check that indentation preserves the snippet."""
    import ast
    import textwrap
    node = _definition(ast.parse(text), name)
    block, replacement = _snippet(new)
    if replacement.name != node.name or isinstance(node, ast.ClassDef) != isinstance(replacement, ast.ClassDef):
        raise ValueError("replacement must preserve the definition's name and kind")
    first = min([node.lineno] + [d.lineno for d in node.decorator_list]) - 1
    lines = io.StringIO(text, newline="").readlines()  # only Python source line endings
    prefix = lines[first][:node.col_offset]
    block = textwrap.indent(block, prefix).replace("\n", _newline(text))
    out = "".join(lines[:first]) + block + "".join(lines[node.end_lineno:])
    if ast.dump(_definition(ast.parse(out), name)) != ast.dump(replacement):
        raise ValueError("reindenting changes the replacement, check multiline strings")
    return out


def _main_guard(node):
    import ast
    if not isinstance(node, ast.If):
        return False
    test = node.test
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq)):
        return False
    pair = (test.left, test.comparators[0])
    return (any(isinstance(x, ast.Name) and x.id == "__name__" for x in pair)
            and any(isinstance(x, ast.Constant) and x.value == "__main__" for x in pair))


def append_block(text, new):
    """Insert a new definition before the module's main guard or at EOF."""
    import ast
    block, addition = _snippet(new)
    body = ast.parse(text).body
    if any(getattr(node, "name", None) == addition.name for node in body):
        raise ValueError(f"definition {addition.name!r} already exists")
    lines = io.StringIO(text, newline="").readlines()  # only Python source line endings
    at = next((node.lineno - 1 for node in body if _main_guard(node)), len(lines))
    nl = _newline(text)
    before, after = "".join(lines[:at]).rstrip("\r\n"), "".join(lines[at:])
    return (before + nl * 3 if before else "") + block.replace("\n", nl) + (nl * 2 + after if after else "")


def _verb_target(args):
    """T-6582. The normal batch path handles ownership, scope, dry runs and atomic replacement."""
    from sampo import cli
    replace = getattr(args, "replace_fn", None)
    append = getattr(args, "append", None)
    src = getattr(args, "from_file", None)
    if replace is None and append is None and src is None:
        return None
    if (replace is None) == (append is None) or getattr(args, "file", None) is not None or not src:
        raise cli.UsageError("sampo edit requires either --replace-fn FILE::NAME or --append FILE with --from SRC")
    if append:
        return append, None
    target, _, name = (replace or "").rpartition("::")
    if not name or not target:
        raise cli.UsageError("sampo edit --replace-fn FILE::NAME --from SRC")
    return target, name


def _series_git(p, *args):
    r = c._git(p.root, *args, fresh=True, proc=True, timeout=30)
    if r.returncode:
        raise c.PolicyError(f"series stopped: could not check git {args[0]} (exit {r.returncode})")
    return r.stdout


def _series_position(p, plan):
    """The parent chain, trees, authors and full messages are the durable checkpoint after a commit."""
    rows, base = plan["commits"], plan["base"]
    if _series_git(p, "symbolic-ref", "HEAD").strip() != "refs/heads/" + plan["branch"]:
        raise c.PolicyError("series stopped: wrong destination branch")
    chain = _series_git(p, "log", "--first-parent", "-z", f"--max-count={len(rows) + 1}",
                        "--no-show-signature", "--no-notes", "--encoding=UTF-8",
                        "--format=%H%x00%P%x00%T%x00%an <%ae>%x00%at %ai%x00%B", base + "..HEAD", "--")
    parts = chain.split("\0")
    if parts.pop() or len(parts) % 6 or len(parts) > 6 * len(rows):
        raise c.PolicyError("series stopped: unexpected history beyond the reviewed prefix")
    parent = base
    for n, i in enumerate(reversed(range(0, len(parts), 6))):
        sha, actual, tree, author, stamp, message = parts[i:i+6]
        date = stamp.split()[0] + " " + stamp.split()[-1]
        row = rows[n]
        if (actual, tree, author, date, message) != (parent, row["tree"], row["author"], row["date"], row["message"]):
            raise c.PolicyError(f"series stopped: history differs from the reviewed prefix at commit {n+1}")
        parent = sha
    if _series_git(p, "rev-parse", "HEAD").strip() != parent:
        raise c.PolicyError("series stopped: HEAD moved or the reviewed base is absent")
    return len(parts) // 6, parent


def _series_dirty(p):
    return {r for r in _series_git(p, "status", "--porcelain", "-z", "--untracked-files=no").split("\0") if r}


def _series_marker(p, task_id, plan, n, parent):
    return os.path.join(p.dir, "series-pending.json"), json.dumps([task_id, plan["digest"], n, parent])


def _series_step(p, task_id, plan, n, parent):
    import shlex
    import time
    from sampo import cli, lanes, secrets
    def moved():
        return (_series_git(p, "symbolic-ref", "HEAD").strip() != "refs/heads/" + plan["branch"]
                or _series_git(p, "rev-parse", "HEAD").strip() != parent
                or any(os.path.exists(os.path.join(p.root, ".git", flag)) for flag in lanes._MID_OPERATION))

    row = plan["commits"][n]
    files = row["files"]
    marker, key = _series_marker(p, task_id, plan, n, parent)
    paths = {f: os.path.join(p.root, f) for f in files}
    added = [name for name, (old, _) in files.items() if old is None]
    intent = {" A " + name for name in added}
    tracked = {" M " + name for name in files if name not in added}
    add = ["--literal-pathspecs", "add", "--intent-to-add", "--", *added]
    if any(os.path.realpath(path) != path or not os.path.isdir(os.path.dirname(path))
           or (not os.path.isfile(path) and (f not in added or os.path.lexists(path)))
           for f, path in paths.items()):
        raise c.PolicyError("expected regular files at the reviewed paths in existing directories")
    if secrets.scan_text(row["message"]):
        raise c.PolicyError("commit message failed the credential check")
    with c.lock(p.dir):
        b = _task(p)
        if b.id != task_id:
            raise c.PolicyError("focused task changed")
        # Unlike a single edit, a series can publish many commits. Recheck the live
        # task's scope under the lock before each one, including resumed writes.
        scope = b.meta.get("scope")
        if not isinstance(scope, list) or not scope or not all(isinstance(s, str) and s.strip() for s in scope):
            raise c.PolicyError(f"series requires a non-empty task scope for {task_id}")
        problems = _check(p, b, sorted(paths.values()))
        if problems:
            raise c.PolicyError(c.joinmore(problems, 4))
        pending = os.path.isfile(marker) and _read(marker) == key
        dirty = _series_dirty(p)
        if dirty and (not pending or dirty - (tracked | intent)):
            raise c.PolicyError("tracked edits present, keep them separate from the series")
        if added:
            if any(secrets.scan_text(files[f][1]) for f in added):
                raise c.PolicyError("a new file failed the credential check")
            ignored = c._git(p.root, "check-ignore", "--no-index", "--", *added, proc=True, fresh=True, timeout=30)
            if ignored.returncode != 1:
                raise c.PolicyError("cannot add an ignored or unchecked path")
            cli.guard_stored(p, b, shlex.join(["git", *add]))
        before, changed = {}, {}
        for name, (old, new) in files.items():
            path = paths[name]
            found = None if old is None and not os.path.lexists(path) else _read(path)
            if pending and found == new:
                continue
            if found != old:
                raise c.PolicyError(f"{name} differs from the reviewed input")
            before[path], changed[path] = old, new
        if moved():
            raise c.PolicyError("checkout moved or another git operation is active")
        c.refuse_if_paused(p)
        cmd = ["--literal-pathspecs", "commit", "--only", "--cleanup=verbatim",
               "--author=" + row["author"], "--date=" + row["date"]]
        cli.guard_stored(p, b, shlex.join(["git", *cmd, "--", *files]))
        c.write_atomic(marker, key, mode=0o600)
        if changed:
            _write(changed, before, create=bool(added))
    # git commit --only keeps other paths out even if another writer stages something late.
    # Leave hooks enabled and never remove an index.lock or silently discard a concurrent edit.
    if cli._dry_leaks(p.root, list(files), list(files), expected_tree=row["tree"]) != []:
        raise c.PolicyError("credential or reviewed tree check failed")
    with tempfile.NamedTemporaryFile() as msg:
        msg.write(row["message"].encode("utf-8"))
        msg.flush()
        for attempt, delay in enumerate((0, .25, 1)):
            if delay:
                time.sleep(delay)
            c.refuse_if_paused(p)
            dirty = _series_dirty(p)
            if (moved() or dirty - intent != tracked
                    or any(os.path.realpath(path) != path or not os.path.isfile(path)
                           or _read(path) != files[f][1] for f, path in paths.items())):
                raise c.PolicyError("the checkout changed before commit")
            # commit --only requires a known path. An intent records no staged contents.
            r = c._git(p.root, *add, proc=True, timeout=30, fresh=True) if intent - dirty else None
            if r is None or not r.returncode:
                if added and (moved() or _series_dirty(p) != tracked | intent
                              or cli._dry_leaks(p.root, list(files), list(files), expected_tree=row["tree"]) != []):
                    raise c.PolicyError("the checkout changed before committing new paths")
                c.refuse_if_paused(p)
                r = c._git(p.root, *cmd, "-F", msg.name, "--", *files, proc=True, timeout=120, fresh=True)
                if not r.returncode:
                    break
            if "index.lock" not in r.stderr or "File exists" not in r.stderr:
                raise c.PolicyError(f"git refused publication (exit {r.returncode}), inspect the pending edits")
            if attempt == 2:
                raise c.PolicyError("index.lock busy after three attempts, retry the same reviewed series")
    completed, head = _series_position(p, plan)
    if completed != n + 1:
        raise c.PolicyError("unexpected commit count after publication")
    os.unlink(marker)
    return head


def _series_progress(p, plan, n, parent):
    # A step can fail after git commit succeeds. Count only a freshly verified prefix.
    total = len(plan["commits"])
    try:
        completed, head = _series_position(p, plan)
    except (c.PolicyError, OSError, UnicodeError):
        try:
            head = _series_git(p, "rev-parse", "--verify", "HEAD").strip()
        except (c.PolicyError, OSError, UnicodeError):
            head = "unavailable"
        return f"last confirmed {n}/{total} commits at {parent}, current prefix unverified, HEAD {head}"
    return f"{completed}/{total} commits landed, HEAD {head}"


def _publish_series(p, plan, digest):
    from sampo import cli, train
    if p.lane or not os.path.isdir(os.path.join(p.root, ".git")) or c.headless_lane() or c.headless_pilot(p):
        raise c.PolicyError("a series requires the supervised main checkout")
    if digest is None:
        return _series_position(p, plan)[0]
    if digest != plan["digest"]:
        raise c.PolicyError("manifest digest changed, review the series again")
    with cli._trunk_turn(p), train.publication_lock(p):
        first, parent = _series_position(p, plan)
        task = _task(p)
        # Git can publish the final commit just before the process stops. A complete
        # replay has no next step to replace that pending record. Preview stays read only.
        if first and first == len(plan["commits"]):
            previous = _series_git(p, "rev-parse", "--verify", parent + "^").strip()
            marker, key = _series_marker(p, task.id, plan, first - 1, previous)
            if os.path.lexists(marker):
                with c.lock(p.dir):
                    with c.open_regular(marker) as f:
                        matches = f.read(len(key) + 1) == key.encode()
                    if matches and _task(p).id == task.id and _series_position(p, plan) == (first, parent):
                        c.refuse_if_paused(p)
                        os.unlink(marker)
            return first
        # The Git runner strips inherited GIT_* values. Check identity in that same
        # environment before creating a pending record or changing a reviewed file.
        if first < len(plan["commits"]) and not c._git(p.root, "var", "GIT_COMMITTER_IDENT", fresh=True).strip():
            raise c.PolicyError("series needs a Git committer identity. Check git var GIT_COMMITTER_IDENT")
        for n in range(first, len(plan["commits"])):
            try:
                parent = _series_step(p, task.id, plan, n, parent)
            except (c.PolicyError, OSError, UnicodeError) as exc:
                progress = _series_progress(p, plan, n, parent)
                source = plan["commits"][n]["source"][:12]
                raise c.PolicyError(f"series stopped at commit {n+1} ({source}), {progress}: {exc}") from None
        return len(plan["commits"])


HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@")  # T-10897: a hunk's old and new line counts
HEADER_REFUSED = ("Binary files", "GIT binary patch", "old mode", "new mode", "new file mode", "deleted file mode",
                  "rename ", "copy ", "similarity index")


def _diff_path(name):
    """T-10897: the project-relative path a diff's +++ line names (git's b/ prefix dropped); an absolute path or one
    that climbs out of the project is refused."""
    path = name[2:] if name.startswith("b/") else name
    if not path or path.startswith("/") or ".." in path.split("/"):
        raise ValueError(f"{name}: a path outside the project can't be edited")
    return path


def diff_spec(text):
    """T-10897: a unified diff as edit specs, one per hunk: the hunk's old side (its context and removed lines) must be in
    the file exactly, so a stale hunk changes nothing when the batch is all or none. Refused, as text the edit can't
    apply: binary and mode or rename changes, a new or deleted file, a hunk with no context, a path outside the project,
    and a hunk whose lines and counts disagree (a diff cut short). A line ends at its newline alone, and "\\ No newline
    at end of file" takes the newline off the line above it."""
    spec, path, hunk, tag, old_left, new_left = [], None, None, "", 0, 0
    if "\r\n" in text and text.count("\r\n") == text.count("\n"):
        text = text.replace("\r\n", "\n")  # saved with CRLF throughout, headers too: the line ends are the save's
    for line in re.findall(r"[^\n]*\n|[^\n]+", text):  # splitlines also breaks at a form feed, U+2028 and a lone \r
        if hunk is not None and line.startswith("\\"):
            for side in (0,) if tag == "-" else (1,) if tag == "+" else (0, 1):
                hunk[side][-1:] = [x.removesuffix("\n") for x in hunk[side][-1:]]
            continue
        if hunk is not None and (old_left > 0 or new_left > 0):  # inside a hunk: its counts say when it ends
            tag = line[:1]
            if tag in (" ", "\n", "\r"):  # a context line (an emptied one may lose its space)
                body = line[1:] if tag == " " else line
                hunk[0].append(body)
                hunk[1].append(body)
                old_left, new_left = old_left - 1, new_left - 1
            elif tag == "-":
                hunk[0].append(line[1:])
                old_left -= 1
            elif tag == "+":
                hunk[1].append(line[1:])
                new_left -= 1
            else:
                raise ValueError("a hunk's line count and its text disagree")
            if old_left < 0 or new_left < 0:
                raise ValueError("a hunk's line count and its text disagree")
            continue
        if hunk is not None and line[:1] in (" ", "+", "-") and not line.startswith(("--- ", "+++ ", "-- ")):
            raise ValueError("a hunk's line count and its text disagree")  # more lines than its counts: never dropped
        if line.strip():
            hunk = None  # a header or a mail's text: what follows is no part of the last hunk
        if line.startswith(HEADER_REFUSED):
            raise ValueError(f"{line.split()[0]} change: fm edit applies text hunks only")
        if line.startswith("+++ "):
            name = line[4:].rstrip("\r\n").split("\t")[0]  # diff -u puts a time after a tab
            if name == "/dev/null":
                raise ValueError("a deleted file: fm edit doesn't delete files")
            path = _diff_path(name)
            continue
        m = HUNK.match(line)
        if m:
            if path is None:
                raise ValueError("a hunk before its file header")
            old_left, new_left = int(m.group(1) or 1), int(m.group(2) or 1)
            hunk = ([], [])
            spec.append((path, hunk))
    if old_left > 0 or new_left > 0:
        raise ValueError("the diff ends inside a hunk: its last lines are missing")
    for f, (old, _) in spec:
        if not "".join(old):
            raise ValueError(f"{f}: a hunk with no context can't be placed: give the diff its context lines")
    return [(f, "".join(old), "".join(new), False) for f, (old, new) in spec]


def _whole_lines(text, old, new):
    """T-10897: whether a hunk's old side, found once in text, is whole lines of it: it starts a line, and a side with no
    final newline is the file's end (else the edit would join two lines)."""
    at = text.find(old)
    return (at == 0 or text[at - 1] == "\n") and (
        old.endswith("\n") and (not new or new.endswith("\n")) or at + len(old) == len(text))


def tree_spec(p, root):
    """T-10897: the regular files under root that differ from the project's, each as one edit of its whole old text to
    its whole new text. A file the project lacks, a symlink, a mode change, or an empty old file is refused; --from-tree
    never deletes a file the tree lacks. Git's own files and Python's caches are no part of the change."""
    if not os.path.isdir(root):
        raise ValueError(f"{root} isn't a folder")

    def unread(e):  # os.walk passes over a folder it can't list; a change read in part is no change to apply
        raise e
    spec = []
    for dirpath, dirnames, names in os.walk(root, onerror=unread):
        dirnames[:] = sorted(d for d in dirnames if d not in (".git", "__pycache__"))
        for d in dirnames:
            if os.path.islink(os.path.join(dirpath, d)):
                raise ValueError(f"{os.path.relpath(os.path.join(dirpath, d), root)} is a symlink: fm edit copies regular files only")
        for n in sorted(x for x in names if x != ".git"):  # a worktree's .git is a file
            src = os.path.join(dirpath, n)
            rel = os.path.relpath(src, root).replace(os.sep, "/")
            dst = os.path.join(p.root, rel)
            if os.path.islink(src):
                raise ValueError(f"{rel} is a symlink: fm edit copies regular files only")
            if not os.path.isfile(dst) or os.path.islink(dst):
                raise ValueError(f"{rel} isn't a file in the project: fm edit doesn't create files")
            if (os.stat(src).st_mode ^ os.stat(dst).st_mode) & 0o111:
                raise ValueError(f"{rel} changes its mode")
            old, new = _read(dst), _read(src)
            if old == new:
                continue
            if not old:
                raise ValueError(f"{rel} is empty in the project: fm edit can't replace an empty file")
            spec.append((rel, old, new, False))
    return spec


def cmd_edit(args):
    import sys
    from sampo import cli
    p = cli.resolve(args)
    manifest, digest = getattr(args, "series", None), getattr(args, "apply_series", None)
    if manifest is not None or digest is not None:
        from sampo import series
        if not manifest or any(getattr(args, k, None) is not None for k in ("file", "append", "from_file", "replace_fn")):
            raise cli.UsageError("use --series MANIFEST separately from other edit inputs")
        if digest is not None and args.dry_run:
            raise cli.UsageError("--apply-series cannot be used with --dry-run")
        plan = series.read_series(p.root, manifest)
        completed = _publish_series(p, plan, digest)
        info = {k: plan[k] for k in ("digest", "base", "branch")}
        info.update(total=len(plan["commits"]), completed=completed, tree=plan["commits"][-1]["tree"],
                    applied=digest is not None)
        prefix = "preview" if digest is None else "applied"
        return cli.out(args, info, f"{prefix} on {info['branch']}, {completed}/{info['total']} commits landed\n"
                       f"target tree {info['tree']}\nmanifest SHA-256 {info['digest']}")
    try:
        src = getattr(args, "file", None)
        verb = _verb_target(args)
        diff_src, tree_src = getattr(args, "from_diff", None), getattr(args, "from_tree", None)  # T-10897
        if sum(bool(x) for x in (verb, src, diff_src, tree_src)) > 1:
            raise cli.UsageError("fm edit: use one input: --file, --from-diff, --from-tree, or a --replace-fn/--append verb")
        if verb:
            spec = [(verb[0], None, None, False)]
        elif diff_src:
            with open(diff_src, encoding="utf-8", newline="") as f:  # each line's own ending is part of the change
                spec = diff_spec(f.read())
        elif tree_src:
            spec = tree_spec(p, tree_src)
        elif src:  # a builder writes the batch with its Write tool: its isolation refuses heredocs
            with open(src, encoding="utf-8") as f:
                spec = parse_spec(f.read())
        else:
            spec = parse_spec(sys.stdin.read())
    except OSError as e:
        raise cli.UsageError(f"fm edit: can't read {e.filename}: {e.strerror}")
    except (ValueError, json.JSONDecodeError) as e:
        raise cli.UsageError(f"fm edit: {e}")
    b = _task(p)
    paths = {os.path.realpath(os.path.join(p.root, f)) for f, *_ in spec}
    problems = _check(p, b, sorted(paths))
    texts, counts, originals = {}, {}, {}
    for f, old, new, every in spec:
        path = os.path.realpath(os.path.join(p.root, f))
        if path not in texts:
            try:
                texts[path] = originals[path] = _read(path)
            except (OSError, UnicodeDecodeError) as e:
                problems.append(f"{f}: can't read ({e.__class__.__name__})")
                texts[path] = None
        if texts[path] is None:
            continue
        if "\0" in texts[path]:  # T-1424: binary, as fm code refuses it too
            problems.append(f"{f}: has NUL bytes: fm edit rewrites text files only")
            texts[path] = None
            continue
        if verb:
            if problems:
                continue
            try:
                snippet = _read(args.from_file)
                original = texts[path]
                out = replace_fn(original, verb[1], snippet) if verb[1] else append_block(original, snippet)
                compile(out, f, "exec", dont_inherit=True)  # also reject invalid control flow before writing
            except (OSError, ValueError, SyntaxError, RecursionError) as exc:
                raise cli.UsageError(f"sampo edit {f}: {exc}") from None
            texts[path], counts[path] = out, 1
            continue
        n = texts[path].count(old) if old else 0
        crlf = texts[path].count("\r\n") * 2 > texts[path].count("\n")
        if not n and old and crlf and "\r" not in old and "\n" in old:  # T-1424: LF text, as read, in a CRLF file
            old, new = old.replace("\n", "\r\n"), new.replace("\r\n", "\n").replace("\n", "\r\n")
            n = texts[path].count(old)
        if not n:
            problems.append(f"{f}: old text not found: {c.fit(old.splitlines()[0] if old else '(empty)', 60)!r}")
        elif n > 1 and not every:
            problems.append(f"{f}: old text found {n} times; make it unique or mark the entry all")
        elif diff_src and not _whole_lines(texts[path], old, new):
            problems.append(f"{f}: a hunk's lines aren't whole lines there: {c.fit(old.splitlines()[0], 60)!r}")
        else:
            texts[path] = texts[path].replace(old, new)
            counts[path] = counts.get(path, 0) + n
    if problems:
        raise cli.UsageError("nothing written:\n" + "\n".join(f"  {x}" for x in problems))
    changed = {path: t for path, t in texts.items() if t is not None and t != originals[path]}
    lines = [f"{os.path.relpath(path, p.root)}: {counts.get(path, 0)} replacement{'s' * (counts.get(path, 0) != 1)}"
             for path in sorted(texts)]
    if not getattr(args, "dry_run", False):
        try:
            _write(changed, originals)
        except OSError as e:
            raise cli.UsageError(f"nothing written: {e}")
    cli.out(args, {"files": {os.path.relpath(k, p.root): counts.get(k, 0) for k in texts},
                     "written": not getattr(args, "dry_run", False)},
              "\n".join(lines) + ("\n(dry run: nothing written)" if getattr(args, "dry_run", False) else ""))


def cmd_sub(args):
    from sampo import cli
    p = cli.resolve(args)
    try:
        rx = re.compile(args.pattern, re.M)
    except re.error as e:
        raise cli.UsageError(f"fm sub: bad pattern: {e}")
    root = os.path.realpath(p.root)
    scope = _scope_of(p)  # T-3763: a sibling-repo file is matched only when the task's scope names it
    files = sorted({r for g in args.glob or ["**/*"] for f in glob.glob(os.path.join(p.root, g), recursive=True)
                    for r in [os.path.realpath(f)] for rel in [os.path.relpath(r, root).replace(os.sep, "/")]
                    if os.path.isfile(r) and (not rel.startswith("../") or _names_outside(rel, scope, _folds_case(root)))
                    and "/.git/" not in "/" + rel + "/"})  # review: inside the project (or named), never .git
    hits, skipped, before = {}, 0, {}
    for path in files:
        try:
            text = _read(path)
        except (OSError, UnicodeDecodeError):
            skipped += 1
            continue
        try:
            new, n = rx.subn(args.repl, text)
        except (re.error, IndexError) as e:
            raise cli.UsageError(f"fm sub: bad replacement: {e}")
        if n:
            hits[path] = (new, n)
            before[path] = text
    lines = [f"{os.path.relpath(k, p.root)}: {n}" for k, (_, n) in hits.items()]
    total = sum(n for _, n in hits.values())
    if args.apply:
        if len(hits) > args.max:
            raise cli.UsageError(f"{len(hits)} files match, more than --max {args.max}: narrow --glob or raise --max")
        b = _task(p)
        why = _check(p, b, list(hits))
        if why:
            raise cli.UsageError("nothing written:\n" + "\n".join(f"  {x}" for x in why))
        try:
            _write({k: new for k, (new, _) in hits.items()}, before)
        except OSError as e:
            raise cli.UsageError(f"nothing written: {e}")
    cli.out(args, {"files": {os.path.relpath(k, p.root): n for k, (_, n) in hits.items()}, "written": bool(args.apply)},
              (("\n".join(lines) + f"\n{total} match(es) in {len(hits)} file(s)" + ("" if args.apply else
               "; preview only: --apply writes them")) if hits else "No match.")
              + (f" ({skipped} file(s) not UTF-8 text, not searched)" if skipped else ""))


# T-8681. Shape suggests related sites. Only the exact reviewed rule, never similarity, authorizes a substitution.
_SWEEP_TOKEN = re.compile(r'''"[^"\n]*"|'[^'\n]*'|\w+|[^\w\s]''')


def _site_shape(line):
    import hashlib
    shape = ["L" if token[0] in "\"'" else "N" if token.isdigit() else "I" if token.isidentifier() else token
             for token in _SWEEP_TOKEN.findall(line)]
    return hashlib.sha256(json.dumps(shape).encode()).hexdigest()[:16]


def _symbols(rel, text):
    """Inner definitions win. Leave unknowns blank instead of guessing across a scope boundary."""
    import ast
    if not rel.endswith(".py"):
        return []
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return []
    return [(n.lineno, n.end_lineno, n.name) for n in ast.walk(tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]


def _sweep_changes(root, pattern, replacement, glob_pattern, only=None, *, manifest=None, require_text=False):
    """Read a bounded set of tracked files, preserving original line endings. No untracked or hidden files."""
    import fnmatch
    from sampo import cli
    if (not pattern or max(len(pattern), len(replacement)) > 512 or any(x in pattern + replacement for x in "\r\n")
            or not re.fullmatch(r"(?:[^\\.^$*+?{}\[\]()|]|\\[\\.^$*+?{}\[\]()|])+", pattern)):
        raise cli.UsageError("batch --sweep takes single-line literal text with regex punctuation escaped")
    needle = re.sub(r"\\(.)", r"\1", pattern)
    tracked = c._git(root, "ls-files", "-z", timeout=30, fail=None, fresh=True)
    if tracked is None:
        raise cli.UsageError("cannot list tracked files for this sweep")
    original, changed, clusters = {}, {}, {}
    files = size = sites = 0
    saw_text = False
    for rel in dict.fromkeys(tracked.split("\0")):
        if not rel or any(x.startswith(".") for x in rel.split("/")) or not fnmatch.fnmatchcase(rel, glob_pattern):
            continue
        files += 1
        path = os.path.join(root, rel)
        if (not rel.isprintable() or "\ufffd" in rel or os.path.isabs(rel) or os.path.realpath(path) != path
                or not os.path.isfile(path)):
            raise cli.UsageError(f"unsafe or missing tracked file {rel!r}, narrow --glob")
        length = os.path.getsize(path)
        size += length
        if files > 4000 or size > 32 << 20 or length > 1 << 20:
            raise cli.UsageError("sweep input exceeds 4000 files, 32 MiB total or 1 MiB per file, narrow --glob")
        with open(path, "rb") as f:
            raw = f.read((1 << 20) + 1)
        if len(raw) != length:
            raise cli.UsageError(f"{rel} changed during the sweep")
        if b"\0" in raw:
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeError:
            continue
        saw_text = True
        if manifest is not None:
            manifest[0][rel] = path
        if needle not in text:
            continue
        if len(original) >= 64 or text.count(needle) > 2000:
            raise cli.UsageError("sweep exceeds 64 changed files or 2000 substitutions per file, narrow --glob")
        new = text.replace(needle, replacement)
        if needle in new:
            raise cli.UsageError(f"non-idempotent sweep in {rel}: the replacement leaves a match")
        if manifest is not None and len(new.encode()) > 1 << 20:
            raise cli.UsageError("queued sweep output exceeds 1 MiB per file, narrow --glob")
        original[path] = text
        symbols = _symbols(rel, text) if manifest is None else []
        lines = io.StringIO(text, newline="").readlines()
        selected = False
        for i, line in enumerate(lines, 1):
            if needle not in line:
                continue
            sites += 1
            if sites > 500 or len(line) > 8192:
                raise cli.UsageError("sweep exceeds 500 sites or 8192 characters on one matching line, narrow --glob")
            if manifest is not None:
                after = line.replace(needle, replacement)
                if not after:
                    raise cli.UsageError("a queued sweep must preserve the final line")
                manifest[1].append((f"{rel}:{i}", _site_hash(line), _site_hash(after)))
                continue
            symbol = next((name for a, b, name in reversed(symbols) if a <= i <= b), None)
            shape = _site_shape(line)
            clusters.setdefault(shape, []).append({"site": f"{rel}:{i}", "symbol": symbol})
            if only is None or only == shape:
                lines[i - 1] = line.replace(needle, replacement)
                selected = True
        if selected:
            changed[path] = "".join(lines)
    if require_text and not saw_text:
        raise cli.UsageError("sweep check selected no tracked UTF-8 text files, check --glob")
    return original, changed, [{"shape": key, "sites": rows} for key, rows in clusters.items()]


def _sweep_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _sweep_row(site, before, after):
    if not isinstance(site, str):
        return False
    rel, _, number = site.rpartition(":")
    return (rel.isprintable() and len(rel.encode()) <= 4096 and "\ufffd" not in rel
            and all(part and not part.startswith(".") for part in rel.split("/"))
            and re.fullmatch(r"[1-9][0-9]{0,6}", number) and _sweep_digest(before) and _sweep_digest(after)
            and before != after)


def _sweep_stamp(value):
    return type(value) in (int, float) and 0 <= value < 1e11  # leave claims.iso room for the lease deadline


def _sweep_load(path, key):
    """A missing queue can be created. A damaged queue must never silently forget a pass or a lease."""
    try:
        with c.open_regular(path) as stream:
            raw = stream.read((8 << 20) + 1)
        if len(raw) > 8 << 20:
            raise ValueError
        state = json.loads(raw)
        sites = state["sites"]
        if (set(state) != {"key", "sites"} or state["key"] != key or not isinstance(sites, dict)
                or not 1 <= len(sites) <= 500 or json.dumps(state, ensure_ascii=False).encode() != raw):
            raise ValueError
        for site, row in sites.items():
            if (set(row) != {"before", "after", "failures", "passed", "lease"}
                    or not _sweep_row(site, row["before"], row["after"])
                    or type(row["failures"]) is not int or not 0 <= row["failures"] <= 3
                    or (row["passed"] is not None and (not _sweep_digest(row["passed"]) or row["failures"]))):
                raise ValueError
            lease = row["lease"]
            if lease is not None and (row["passed"] or row["failures"] == 3 or set(lease) != {"owner", "ticket", "at"}
                                      or not _sweep_digest(lease["owner"]) or not _sweep_digest(lease["ticket"])
                                      or not _sweep_stamp(lease["at"])):
                raise ValueError
        return sites, raw
    except FileNotFoundError:
        return {}, b""
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise c.PolicyError("sweep queue is unreadable or damaged, restore it before continuing") from None


def _sweep_queue(p, key, owner, rows, read_digest, *, token=None, outcome=None, now=None):
    """T-8682: register and claim one site, or acknowledge one lease after the caller's checks.
    Site passes are checkout-specific observations, never a task close or permission to edit."""
    import contextlib
    import hashlib
    import secrets
    import time
    from sampo import claims

    def expired(lease):
        start = lease["at"]
        return claims.expired(dict(at=claims.iso(start), until=claims.iso(start + 600)), now)

    def digest(value):
        return hashlib.sha256(value.encode()).hexdigest()

    escalated = []

    def failed(site, row, reason):
        row["lease"] = None
        row["failures"] += 1
        if row["failures"] == 3:
            escalated.append(dict(queue=key, site=digest(site), reason=reason, failures=3))

    reporting = token is not None or outcome is not None
    if not _sweep_digest(key) or not _sweep_digest(owner):
        raise c.PolicyError("invalid sweep identity")
    if reporting and (not _sweep_digest(token) or outcome not in ("pass", "fail")):
        raise c.PolicyError("a sweep report needs its claim token and pass or fail")
    path = os.path.join(p.dir, "sweep-" + key + ".json")
    lock = c.lock_wait(path + ".lock", 10)
    if lock is None:
        raise c.PolicyError("cannot lock sweep queue")
    with lock:
        now = time.time() if now is None else now
        if not _sweep_stamp(now):
            raise c.PolicyError("invalid sweep clock")
        sites, original = _sweep_load(path, key)
        selected = ticket = None
        requires_edit = False
        if reporting:
            wanted = digest(token)
            for site, row in sites.items():
                lease = row["lease"]
                if lease and lease["ticket"] == wanted:
                    if lease["owner"] != owner or now < lease["at"] or expired(lease):
                        raise c.PolicyError("wrong owner or expired sweep claim")
                    actual = read_digest(site)
                    if actual != row["after"] and (outcome == "pass" or actual != row["before"]):
                        raise c.PolicyError("sweep site missing or changed since the claim")
                    selected = site
                    if outcome == "pass":
                        row.update(passed=owner, lease=None, failures=0)
                    else:
                        failed(site, row, "fail")
                    break
            if selected is None:
                raise c.PolicyError("no matching sweep claim")
        else:
            for item in rows:
                if not isinstance(item, (list, tuple)) or len(item) != 3 or not _sweep_row(*item):
                    raise c.PolicyError("invalid sweep site or digest")
                site, before, after = item
                row = sites.setdefault(site, dict(before=before, after=after, failures=0, passed=None, lease=None))
                if (row["before"], row["after"]) != (before, after):
                    raise c.PolicyError("sweep site has a conflicting manifest, preview again")
                if len(sites) > 500:
                    raise c.PolicyError("sweep queue exceeds 500 sites, narrow the sweep")
        pending = leased = held = drifted = 0
        for site, row in sites.items():
            if row["lease"]:
                if not expired(row["lease"]):
                    leased += 1
                    continue
                failed(site, row, "expired")
            if row["failures"] == 3:
                held += 1
                continue
            current = actual if reporting and selected == site else read_digest(site)
            if row["passed"]:
                if current == row["after"]:
                    continue
                if row["passed"] != owner:
                    # A sibling may still be on the pre-merge version. It cannot undo the owner's pass.
                    drifted += 1
                    continue
                row["passed"] = None
            if current not in (row["before"], row["after"]):
                drifted += 1
            elif selected is not None:
                pending += 1
            else:
                selected, ticket = site, secrets.token_hex(32)
                requires_edit = current == row["before"]
                row["lease"] = dict(owner=owner, ticket=digest(ticket), at=now)
                leased += 1
        saved = json.dumps(dict(key=key, sites=sites), ensure_ascii=False).encode()
        if sites and saved != original:
            try:
                c.write_atomic(path, saved, mode=0o600)
            except OSError:
                raise c.PolicyError("could not persist the sweep queue, check project storage") from None
    for event in escalated:
        with contextlib.suppress(OSError, c.LockTimeout):
            c.log_event(p, "sweep_site_held", data=event, wait=False)
    return dict(site=selected, token=ticket, requires_edit=requires_edit, pending=pending, leased=leased,
                held=held, drifted=drifted, remaining=pending + leased + held + drifted,
                failures=sites[selected]["failures"] if selected is not None else 0)


def _sweep_briefs(args, task, clusters, digest):
    """T-8681: the lead can pass each result separately. These are instructions, never new grants or task records."""
    from sampo import cli, lanes
    checks = [cmd for _, cmd in task.verify_cmds()]
    fields = [task.title, *checks, *(row[key] for g in clusters for row in g["sites"]
                                    for key in ("site", "symbol") if row[key])]
    terms = c.private_terms()
    if any(c.redact_local(c.redact_output(field, command=True), terms) != field for field in fields):
        raise c.PolicyError("remove private text from the selected task or sites before sharing sweep briefs")
    briefs, lines = [], []
    for group in clusters:
        packet = dict(owner=task.id, goal=task.title, checks=checks, digest=digest, **group,
                      instruction="Work only on the listed sites. Run the task checks after replay. "
                                  "Report remaining sites to the lead before landing.")
        lines.append(lanes.brief_size_check(task.id, json.dumps(packet, indent=2)))
        briefs.append(packet)
    return cli.out(args, dict(briefs=briefs, digest=digest, written=False, verified=False),
                   "\n\n".join(lines) or "No matching sites to assign.")


def cmd_sweep(args):
    """Preview an exact manifest or apply that manifest under the same guard as an Edit. No task or credit is created."""
    import hashlib
    from sampo import cli
    if (args.ids or args.suggest or args.title is not None or args.drop is not None or args.to is None
            or (args.apply or args.briefs) != (args.expect is not None)
            or (args.only_shape is not None and not (args.apply or args.briefs))):
        raise cli.UsageError("sampo batch --sweep RULE --to TEXT [--glob PATTERN] "
                             "[--apply --expect DIGEST | --briefs --expect DIGEST | --check-empty]")
    p = cli.resolve(args, create=False)
    root = os.path.realpath(p.root)
    active = c.active_brief_fast(p, p.lane)
    pattern = args.glob if args.glob is not None else "*"
    # T-14596: check the original input too. Redaction can shorten a replacement.
    if len(args.to) > 512 or any(x in args.to for x in "\r\n"):
        raise cli.UsageError("batch --sweep takes a single-line replacement of at most 512 characters")
    replacement = c.redact_local(c.redact(args.to))
    queue = args.claim_site or args.settle_site is not None or args.fail_site is not None
    manifest = ({}, []) if queue else None
    before = c.worktree_id(root) if args.settle_site is not None else None
    original, changed, clusters = _sweep_changes(root, args.sweep, replacement, pattern, args.only_shape,
                                                 manifest=manifest, require_text=args.check_empty)
    if queue:
        return _site_action(args, p, active, pattern, replacement, *manifest, before)
    signature = [root, active.id if active else None, args.sweep, replacement, pattern]
    if replacement != args.to:
        # Bind approval to both the requested and effective edits. Only the digest leaves this function.
        signature.append(args.to)
    signature.extend((path, hashlib.sha256(text.encode()).hexdigest()) for path, text in original.items())
    digest = hashlib.sha256(json.dumps(signature).encode()).hexdigest()
    if args.check_empty:
        count = sum(len(g["sites"]) for g in clusters)
        if count:
            raise c.PolicyError(f"{count} sweep sites remain in the tracked selection")
        return cli.out(args, dict(sites=0, written=False, verified=False),
                       "No matches in the selected tracked UTF-8 text. Hidden and binary files are excluded.")
    if args.apply or args.briefs:
        if args.expect != digest:
            raise cli.UsageError("the sweep or its inputs changed: preview again")
        if args.only_shape is not None:
            clusters = [g for g in clusters if g["shape"] == args.only_shape]
            if not clusters:
                raise cli.UsageError("unknown sweep shape: preview again")
        task = _task(p)
        if not active or active.id != task.id:
            raise cli.UsageError("active task changed: preview again")
        if why := _check(p, task, list(changed)):
            raise cli.UsageError("nothing written:\n" + "\n".join(why))
        if args.briefs:
            _site_identity(p, task, args, replacement, pattern)
            return _sweep_briefs(args, task, clusters, digest)
        _write(changed, original)
    count = sum(len(g["sites"]) for g in clusters)
    data = {"sites": count, "clusters": clusters, "digest": digest, "written": bool(args.apply and changed), "verified": False}
    lines = [f"{count} sites in {len(clusters)} shapes across {len(changed)} tracked files"]
    if replacement != args.to:
        data.update(replacement_redacted=True, replacement=replacement)
        lines.append(f"Private text in --to was redacted. Effective replacement is {json.dumps(replacement)}.")
    lines.extend(f"{g['shape']}  {len(g['sites'])} sites  {g['sites'][0]['site']}" for g in clusters[:10])  # bounded preview
    if len(clusters) > 10:
        lines.append(f"{len(clusters) - 10} more shapes, --json lists every site")
    if changed:
        lines.append("Written. Run the task checks before claiming proof." if args.apply else f"Preview only. Add --apply --expect {digest}")
    else:
        lines.append("No matches in the selected tracked UTF-8 text. Hidden and binary files are excluded.")
    return cli.out(args, data, "\n".join(lines))


def _site_hash(text):
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()


def _site_identity(p, task, args, replacement, pattern):
    """One queue per live host and literal rule. Only the claiming task, grant and checkout can report a lease."""
    host = task
    if task.meta.get("batched_in"):
        parent = task.meta["batched_in"]
        host = c.find_brief(p, parent) if isinstance(parent, str) else None
        if not host or host.status in c.CLOSED or task.id not in c._live_members(host, {task.id: task}):
            raise c.PolicyError("sweep site needs a live batch host with this member")
    checks = task.verify_cmds()
    if not task.title.strip() or not task.meta.get("scope"):
        raise c.PolicyError("sweep sites require a task with a goal and a file scope")
    if not checks or any(not cmd or c._hollow_cmd(cmd) or c._masked(cmd) for _, cmd in checks):
        raise c.PolicyError("sweep sites need a runnable check for each acceptance criterion")
    key = _site_hash(json.dumps([host.id, args.sweep, args.to, replacement, pattern]))
    owner = _site_hash(json.dumps([task.id, p.lane, os.path.realpath(p.root), task.title,
                                   task.meta["scope"], [a.text for a in task.acceptance()]]))
    return key, owner


def _site_reader(p, task, paths):
    """Read only tracked, in-scope sweep files, including a file in which the last match has disappeared."""
    from itertools import islice
    streams, checked = {}, {}

    def read_digest(site):
        rel, _, number = site.rpartition(":")
        if rel not in paths:
            return None
        if rel not in streams:
            path = paths[rel]
            if os.path.realpath(path) != path or _check(p, task, [path]):
                return None
            try:
                with c.open_regular(path) as f:
                    raw = f.read((1 << 20) + 1)
                if len(raw) > 1 << 20 or b"\0" in raw:
                    return None
                streams[rel] = io.StringIO(raw.decode("utf-8"), newline="")
            except (OSError, UnicodeError):
                return None
        stream, n = streams[rel], int(number)
        start = checked.get(rel, 0)
        if start >= n:
            stream.seek(0)
            start = 0
        line = next(islice(stream, n - start - 1, None), None)
        checked[rel] = n
        return _site_hash(line) if line is not None else None
    return read_digest


def _site_action(args, p, active, pattern, replacement, paths, rows, before):
    from sampo import cli
    root = os.path.realpath(p.root)
    token = args.settle_site if args.settle_site is not None else args.fail_site
    outcome = "pass" if args.settle_site is not None else "fail" if token is not None else None
    # Take the project lock without copying the replacement or the ticket to its diagnostic label.
    guard = c.lock_wait(os.path.join(p.dir, ".lock"), 10)
    if guard is None:
        raise c.PolicyError("cannot lock the project for a sweep site")
    with guard:
        task = c.active_brief_fast(p, p.lane)
        if not task or not active or task.id != active.id:
            raise c.PolicyError("sweep sites need the same active task, preview again")
        key, owner = _site_identity(p, task, args, replacement, pattern)
        if args.claim_site:
            if why := _check(p, task, list(dict.fromkeys(paths[s.rpartition(":")[0]] for s, _, _ in rows))):
                raise c.PolicyError("cannot claim a sweep site:\n" + "\n".join(why))
        if outcome == "pass":
            tree, world = c.worktree_id(root), c.world(root)[0]
            if not tree or tree != before or not all(task.passed_here(cmd, tree, world) for _, cmd in task.verify_cmds()):
                raise c.PolicyError(f"run task evidence {task.id} --run for every check on this tree before settling a site")
        data = _sweep_queue(p, key, owner, rows, _site_reader(p, task, paths), token=token, outcome=outcome)
    data.update(written=False, verified=False, task=task.id)
    msg = []
    if args.to != replacement:
        data.update(replacement_redacted=True, replacement=replacement)
        msg.append(f"Private text in --to was redacted. Effective replacement is {json.dumps(replacement)}.")
    if outcome:
        msg.append(f"{data['site']} recorded {outcome} for this site only.")
    elif data["site"]:
        action = "Edit this site only" if data["requires_edit"] else "Already edited, check without editing"
        msg.append(f"{data['site']}  {action}. Run the task checks. Report with --settle-site or --fail-site {data['token']}")
    else:
        msg.append("No site available in this checkout.")
    msg.append("{remaining} remaining ({pending} pending, {leased} leased, {held} held, {drifted} changed). "
               "Task verification is separate.".format(**data))
    return cli.out(args, data, "\n".join(msg))
