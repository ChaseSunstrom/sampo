"""T-10544 (child of T-10491): the workspace of a task that is not a code change, and the worker role that runs in it.

A DOCUMENT, ANALYSIS, OPS or MESSAGE task writes under its project's state in work/T-N. Bare-id calls address only
the old unscoped folders. Never use them to infer ownership, migrate files, report history or award evidence.
`inside(tid, path, project=p)` checks whether a path is within that project's task folder. It
answers no for a `..` step, for a path that leaves the folder, and for a symlink that points out of it (the path is
resolved, links followed, before it is compared), so a worker cannot reach the repo or the state through its own folder.
`produced(tid, project=p)` lists the files the task made (relative names, sorted; a link that leaves the folder is not listed).
`brief(kind, ...)` fills templates/brief-kind.md, the per-kind brief the worker reads (plugin/agents/worker.md).
"""
import contextlib
import os
import re
import string

_TID = re.compile(r"T-\d{1,9}\Z")
_ROOT = "work"


def _id(tid):
    tid = str(tid).strip() if isinstance(tid, (str, int)) else ""
    if tid.isdigit():
        tid = f"T-{int(tid):04d}"
    if not _TID.match(tid):
        raise ValueError(f"not a task id: {tid!r}")
    return tid


def root(project=None):
    from sampo import core as c
    if project is None:
        return os.path.join(c.state_dir(), _ROOT)
    if (not isinstance(getattr(project, "slug", None), str) or not c._SLUG_SHAPE.fullmatch(project.slug)
            or getattr(project, "dir", None) != os.path.join(c.projects_dir(), project.slug)):
        raise ValueError("workspace owner does not match the project directory")
    return os.path.join(project.dir, _ROOT)


def path(tid, *, project=None):
    """The task's workspace path, without making it."""
    return os.path.join(root(project), _id(tid))


_PIN_PARENT = os.mkdir in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")


def _anchored(d, project):
    """Trust the configured state root. Reject redirected or foreign project and workspace directories."""
    parent, name = os.path.split(d)
    if project is not None:
        owners = (os.path.dirname(project.dir), project.dir)
        if any(os.path.islink(f) or not os.path.isdir(f) or os.stat(f).st_uid != os.getuid() for f in owners):
            return False
        if any(os.path.lexists(f) and (os.path.islink(f) or not os.path.isdir(f) or os.stat(f).st_uid != os.getuid())
               for f in (parent, d)):
            return False
    expected = os.path.join(os.path.realpath(os.path.dirname(parent)), _ROOT, name)
    return not os.path.islink(parent) and not os.path.islink(d) and os.path.realpath(d) == expected


@contextlib.contextmanager
def _directory(tid, project, *, create=True):
    """Create or reopen a task directory. Keep every lookup below the state root on the checked directory."""
    d = path(tid, project=project)
    parent = os.path.dirname(d)
    if project is None:
        os.makedirs(os.path.dirname(parent), mode=0o700, exist_ok=True)
    if not _anchored(d, project):
        raise ValueError("redirected workspace")
    with contextlib.ExitStack() as stack:
        fd = None
        if _PIN_PARENT:
            flags = os.O_RDONLY | os.O_DIRECTORY
            base = os.path.dirname(parent) if project is None else os.path.dirname(os.path.dirname(project.dir))
            fd = os.open(base, flags)
            stack.callback(os.close, fd)
            if project is not None:
                for folder in ("projects", project.slug):
                    fd = os.open(folder, flags | os.O_NOFOLLOW, dir_fd=fd)
                    stack.callback(os.close, fd)
        for item in (parent, d):
            entry = os.path.basename(item) if fd is not None else item
            if create:
                with contextlib.suppress(FileExistsError):
                    os.mkdir(entry, 0o700, dir_fd=fd)
            if fd is not None:
                fd = os.open(entry, flags | os.O_NOFOLLOW, dir_fd=fd)
                stack.callback(os.close, fd)
            if not _anchored(d, project) or not os.path.isdir(item):
                raise ValueError("redirected workspace")

        def check():
            if fd is not None and not os.path.samestat(os.fstat(fd), os.stat(d, follow_symlinks=False)):
                raise ValueError("task folder changed")

        check()
        yield d, fd
        if not _anchored(d, project):
            raise ValueError("redirected workspace")
        check()


def workspace(tid, *, project=None):
    """Create the private task folder under the work directory, preserving any existing files."""
    with _directory(tid, project) as (d, _):
        return d


def assignment(p, b):
    """The same task number or title in a different project confers no ownership."""
    from sampo import core as c
    task = c._BRIEF_FILE.fullmatch(os.path.basename(b.path or ""))
    if (not task or task[1] != b.id or os.path.dirname(b.path) != os.path.join(p.dir, "tasks")
            or os.path.realpath(b.path) != os.path.join(os.path.realpath(p.dir), "tasks", task[0])):
        raise c.PolicyError("The worker brief belongs to a different task or project.")
    ws = path(b.id, project=p)
    if not _anchored(ws, p):
        raise c.PolicyError("The deliverable workspace is redirected or has a different owner.")
    return ws


def write_brief(p, b, text):
    """Pin the destination until the replacement is complete. Never report a changed folder to the worker."""
    from sampo import core as c
    try:
        assignment(p, b)
        with _directory(b.id, p) as (d, fd):
            target = os.path.join(p.dir, _ROOT, _id(b.id), "BRIEF.md")
            if os.path.dirname(target) != d:
                raise ValueError("different workspace")
            c.write_atomic("BRIEF.md" if fd is not None else target, text, mode=0o600, dirfd=fd)
        return target
    except (OSError, ValueError):
        raise c.PolicyError(f"Cannot safely write {b.id} in this project's task workspace.") from None


def asks_first(p, b):
    from sampo import core as c, kinds
    return kinds.get(b.type).outward or kinds.policy(b.type, {**c.read_meta(p), **b.meta}) == "ask"


def assignment_text(p, b, ask):
    """The complete worker assignment, including the project path and any draft condition."""
    text = brief(b.type, b.id, b.title, b.section("Raw request"), project=p)
    if ask:
        approval = b.meta.get("approval")
        text += ("\n## Approval\nThis task asks first (pending approval: " + str(approval) + "). Write the result as a draft in your "
                 "folder; do not send, post, run or deploy it. A person approves the draft, and only then does an outbox "
                 "send deliver it, once.\n")
    return text


TEXT_LIMIT = 64 * 1024
ARCHIVE_LIMIT = 2 * 1024 * 1024


def _analysis_parts(name, data):
    """Read exactly three bounded files on stdin. Recompute before taking the project lock."""
    import io
    import tempfile
    import zipfile
    import zlib
    from pathlib import Path
    from sampo import core as c, deliverable
    try:
        if len(data) > ARCHIVE_LIMIT:
            raise ValueError
        with zipfile.ZipFile(io.BytesIO(data)) as pack:
            files = pack.namelist()
            sources = [n for n in files if re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}\.csv", n)
                       and ".." not in n]
            if (len(files) != 3 or len(sources) != 1 or set(files) != {name, "checks.json", sources[0]}
                    or sum(i.file_size for i in pack.infolist()) > ARCHIVE_LIMIT
                    or any(i.flag_bits & 1 or i.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                           or i.orig_filename != i.filename for i in pack.infolist())):
                raise ValueError
            parts = {n: pack.read(n) for n in (sources[0], "checks.json", name)}
        with tempfile.TemporaryDirectory() as d:
            for filename, body in parts.items():
                Path(d, filename).write_bytes(body)
            output = os.path.join(d, name)
            spec = deliverable._load_spec(os.path.join(d, "checks.json"), output)
            if (not isinstance(spec, dict) or spec.get("source") != sources[0]
                    or not deliverable.check(output, spec)[0]):
                raise ValueError
        return parts
    except (OSError, ValueError, OverflowError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile,
            zlib.error, deliverable.DeliverableError):
        raise c.PolicyError("Invalid analysis. Submit a ZIP up to 2 MiB with the named .xlsx, its source CSV "
                            "and checks.json. All checked values must match.") from None


def _matches(folder, name, expected):
    import stat
    src = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    with os.fdopen(src, "rb") as stream:
        st = os.fstat(src)
        return (stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_uid == os.getuid()
                and stream.read(len(expected) + 1) == expected)


def _publish_new(folder, name, data):
    tmp = ".submit-" + os.urandom(12).hex()
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
    try:
        with os.fdopen(fd, "wb") as dst:
            dst.write(data)
            dst.flush()
            os.fsync(dst.fileno())
        os.link(tmp, name, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False)
    finally:
        os.unlink(tmp, dir_fd=folder)


def _submit_output(p, b, name, parts):
    """Publish inputs first and the output last. Resume with identical inputs only."""
    from sampo import core as c, deliverable
    ws = assignment(p, b)
    scope = b.meta.get("scope") or []
    if isinstance(scope, str):
        scope = [scope]
    if scope and not (isinstance(scope, list) and len(scope) == len(parts)
                      and all(n in scope or os.path.join(ws, n) in scope for n in parts)):
        raise c.PolicyError("Submit only the exact files named in the task scope.")
    ask = asks_first(p, b)
    if ask and b.meta.get("approval") not in ("pending", "approved"):
        raise c.PolicyError("The task needs its draft assignment before submission.")
    expected = assignment_text(p, b, ask).encode("utf-8")
    with _directory(b.id, p, create=False) as (_, folder):
        if not _matches(folder, "BRIEF.md", expected):
            raise c.PolicyError("The worker assignment no longer matches this task.")
        existing = set(os.listdir(folder))
        extensions = deliverable.ANALYSIS_EXT if b.type == "ANALYSIS" else deliverable.DOC_EXT
        if name in existing or (not scope and any(f.lower() != "brief.md" and f.lower().endswith(extensions)
                                                  for f in existing)):
            raise c.PolicyError("An output already exists. Submit never replaces or adds an ambiguous output.")
        for n in existing.intersection(parts):
            if not _matches(folder, n, parts[n]):
                raise c.PolicyError("Existing analysis input differs from this submission.")
        for n, body in parts.items():
            if n not in existing:
                _publish_new(folder, n, body)


def submit(p, tid, name, data, *, analysis=False):
    """T-14750. Publication never grants a close or changes an approval."""
    from sampo import core as c
    if c.headless_lane() or c.headless_pilot(p) or os.environ.get("FOREMAN_WORKER_OF"):
        raise c.PolicyError("Only the lead can submit a task output.")
    if not _PIN_PARENT or os.link not in os.supports_dir_fd:
        raise c.PolicyError("Submission requires pinned directory support.")
    suffix = "xlsx" if analysis else "(?:md|txt)"
    if (not p or p.lane or not _TID.fullmatch(tid) or name.lower() == "brief.md" or ".." in name
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}\." + suffix, name)):
        raise c.PolicyError("Submit from the main project using a task ID and a new output filename.")
    try:
        if analysis:
            parts = _analysis_parts(name, data)
        else:
            text = data.decode("utf-8") if len(data) <= TEXT_LIMIT else ""
            if not text.strip() or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", text):
                raise c.PolicyError("Submit nonempty UTF-8 text of at most 64 KiB on standard input.")
            parts = {name: data}
        if not _anchored(path(tid, project=p), p):
            raise ValueError("redirected workspace")
        with c.lock(p.dir):
            active = [b for b in c._active_hits(p, for_write=True) if c.active_brief([b])]
            kinds = ("ANALYSIS",) if analysis else ("DOCUMENT", "OPS")
            if (len(active) != 1 or active[0].id != tid or active[0].status != "active" or active[0].type not in kinds):
                raise c.PolicyError("Submit only for the matching focused task after sampo lane brief.")
            _submit_output(p, active[0], name, parts)
    except (OSError, ValueError):
        raise c.PolicyError("Cannot submit. Check the existing worker brief, input and unused filename.") from None


def inside(tid, target, *, project=None):
    """True when target (absolute, or relative to the workspace) is the workspace or lies under it once `..` and every
    symlink are resolved. A path with a `..` step, a NUL or no text is refused outright."""
    try:
        d = path(tid, project=project)
        if not _anchored(d, project):
            return False
        base = os.path.realpath(d)
    except (OSError, ValueError):
        return False
    if not isinstance(target, (str, os.PathLike)):
        return False
    target = os.fspath(target)
    if not isinstance(target, str) or not target.strip() or "\0" in target or ".." in target.replace("\\", "/").split("/"):
        return False
    full = target if os.path.isabs(target) else os.path.join(d, target)
    if project is not None and not any(os.path.commonpath((os.path.abspath(full), folder)) == folder
                                       for folder in (d, base)):
        return False
    real = os.path.realpath(full)
    return real == base or real.startswith(base + os.sep)


def produced(tid, *, project=None):
    """The files the task made under its workspace: relative names, sorted. Empty when there is no workspace yet."""
    d = path(tid, project=project)
    if not _anchored(d, project) or not os.path.isdir(d):
        return []
    base, out = os.path.realpath(d), []
    for here, dirs, files in os.walk(d):
        dirs.sort()
        for name in files:
            full = os.path.join(here, name)
            if os.path.realpath(full).startswith(base + os.sep) and os.path.isfile(full):
                out.append(os.path.relpath(full, d))
    return sorted(out)


def brief(kind, tid, title, request="", workspace_path=None, *, project=None):
    """The per-kind worker brief: templates/brief-kind.md with the task, its kind's done-when and lens, and the folder."""
    from sampo import core as c
    from sampo import kinds
    k = kinds.get(kind)
    if not k:
        raise ValueError(f"not a non-code kind: {kind!r}")
    with open(os.path.join(c.PLUGIN_ROOT, "templates", "brief-kind.md"), encoding="utf-8") as f:
        tpl = string.Template(f.read())
    return tpl.safe_substitute(id=_id(tid), kind=k.name, title=" ".join(str(title).split()), request=str(request).strip(),
                               done_when=k.done_when, lens=k.lens, workspace=workspace_path or path(tid, project=project),
                               outward="yes: it asks first, and goes out only as an approved draft" if k.outward else "no")



@contextlib.contextmanager
def _input(p, tid, file):
    """Read a regular file under this task only. Never follow a replacement link or block on a FIFO."""
    import stat
    if not inside(tid, file, project=p):
        raise ValueError("outside workspace")
    fd = os.open(file, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    with os.fdopen(fd, "rb") as stream:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise ValueError("expected a private regular file")
        yield stream


def _digest(p, tid, file):
    import hashlib
    with _input(p, tid, file) as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
        return digest.hexdigest()


def _output(p, b, extensions):
    """Honor a scoped output, otherwise use the sole top-level deliverable. A worker brief is never evidence."""
    ws = assignment(p, b)
    worker = os.path.join(ws, "BRIEF.md")
    if os.path.lexists(worker):
        expected = brief(b.type, b.id, b.title, b.section("Raw request"), project=p).splitlines()[0].encode()
        with _input(p, b.id, worker) as stream:
            if stream.readline(len(expected) + 2).rstrip(b"\r\n") != expected:
                raise ValueError("different worker assignment")
    scope = b.meta.get("scope") or []
    named = [os.path.relpath(item, ws) if os.path.isabs(item) else item
             for item in ([scope] if isinstance(scope, str) else scope)
             if isinstance(item, str) and item.lower().endswith(extensions) and not re.search(r"[*?\[\]{}]", item)]
    candidates = named or [f for f in produced(b.id, project=p) if os.sep not in f and f.lower().endswith(extensions)]
    candidates = [f for f in candidates if f.lower() != "brief.md"]
    if len(candidates) != 1 or not inside(b.id, candidates[0], project=p):
        raise ValueError("missing or ambiguous deliverable")
    output = os.path.join(ws, candidates[0])
    if os.path.islink(output) or os.path.basename(output).lower() == "brief.md":
        raise ValueError("expected a worker output")
    return output


def _message_evidence(p, b):
    """The workspace identifies the reviewed draft. Only the project's outbox supplies a decision."""
    import hashlib
    import json
    import stat
    from sampo import core as c, deliverable
    from sampo.connectors import outbox, registry

    try:
        with _input(p, b.id, _output(p, b, (".json",))) as stream:
            data = stream.read(registry.MAX_BYTES + 1)
        if len(data) > registry.MAX_BYTES:
            raise ValueError
        draft = json.loads(data.decode("utf-8-sig"), object_pairs_hook=deliverable._unique)
        if not isinstance(draft, dict):
            raise ValueError
        store = outbox.outbox_path(registry.store_path(p))
        st = os.lstat(store)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise ValueError
        box = outbox._load(store)
        row = outbox._find(box, draft["id"])
        actor = "task:" + b.id
        if (row.get("actor") != actor or row.get("mode") != "draft"
                or row.get("status") not in (outbox.SENT, outbox.DISCARDED)
                or not all(registry.NAME.fullmatch(row[key]) for key in ("connector", "action"))
                or not isinstance(row.get("args"), dict) or not row["args"]
                or any(not value or isinstance(value, str) and not value.strip()
                       for key, value in row["args"].items() if key in ("to", "text", "path", "body"))
                or not c.parse_ts(b.meta.get("created")) <= c.parse_ts(row["created"]) <= c.parse_ts(row["updated"])):
            raise ValueError
        for other in box["drafts"].values():
            if other.get("actor") != actor or other is row:
                continue
            if (other.get("status") not in outbox.TERMINAL or c.parse_ts(other["updated"]) > c.parse_ts(row["updated"])
                    or (other["status"] == outbox.FAILED and other["updated"] == row["updated"])):
                raise ValueError
        # Sending or discarding changes just these two fields of a held draft. Any edit requires a fresh copy.
        expected = dict(draft, status=row["status"], updated=row["updated"])
        if (draft.get("status") not in (outbox.HELD, row["status"])
                or json.dumps(expected, sort_keys=True, allow_nan=False) != json.dumps(row, sort_keys=True)):
            raise ValueError
        receipt = json.dumps([p.slug, b.id, row], sort_keys=True).encode()
        return (f"draft {row['id']} {row['status']}, output sha256 {hashlib.sha256(data).hexdigest()}, "
                f"sources sha256 {hashlib.sha256(receipt).hexdigest()}")
    except (registry.ConnectorError, deliverable.DeliverableError, OSError, ValueError, TypeError, KeyError, RecursionError):
        raise c.PolicyError("MESSAGE needs the reviewed draft.json and a matching sent or discarded draft "
                            f"in this project's outbox for task:{b.id}. No decision was made.") from None


def _repo_guides(p, b):
    """The scoped files when a DOCUMENT edits existing guides of this repo: each named, tracked, a Markdown or text file.
    Anything else (a file in the task folder, a glob, an untracked name) is an office deliverable, judged as before."""
    from sampo import core as c
    scope = b.meta.get("scope") or []
    named = [scope] if isinstance(scope, str) else [s for s in scope if isinstance(s, str)]
    if not named or any(re.search(r"[*?\[\]{}]", s) or not s.lower().endswith((".md", ".txt")) for s in named):
        return []
    listed = c.git_names(p.root, "ls-files", timeout=30)
    if listed is None:  # T-14145: unreadable, so no name is a tracked guide: the office judgment, as before
        return []
    tracked = set(listed)
    if all(s in tracked and os.path.isfile(os.path.join(p.root, s)) for s in named):
        return sorted(named)
    return []


def _repo_evidence(p, b, files):
    """T-1765 (kith): the repo's own checks judge a document that edits its guides, not a standalone office file. The
    criteria's verify commands are those checks, so a task without one has no judge and is refused. Each file's digest
    binds this finish to the text the checks read (the same check as an office output's)."""
    import hashlib
    import json
    from sampo import core as c
    if not any(cmd for _, cmd in b.verify_cmds()):
        raise c.PolicyError(f"{b.id} edits repo guides ({', '.join(files)}) with no repo check: give a criterion its "
                            "repo check as the verify command (criterion :: command)", then=f'sampo task ac {b.id} add "<criterion> :: <repo check>"')
    sums = []
    for f in files:
        with open(os.path.join(p.root, f), "rb") as fh:
            sums.append([f, hashlib.sha256(fh.read()).hexdigest()])
    digest = hashlib.sha256(json.dumps([p.slug, b.id, b.type, sums]).encode()).hexdigest()
    return f"repo guides sha256 {digest} ({', '.join(files)}) judged by their checks"


def _repo_ops_file(p, b):
    """T-14827: the repo file an OPS close delivers: its one scoped, non-glob .md, .txt or .docx file under the project
    root, when the criterion's verify command names that same file. A link on the way, a path outside the root, or a
    file no check names is None, so the workspace rule judges the task as before."""
    from sampo.deliverable import DOC_EXT
    scope = b.meta.get("scope") or []
    named = [scope] if isinstance(scope, str) else [s for s in scope if isinstance(s, str)]
    if len(named) != 1 or re.search(r"[*?\[\]{}]", named[0]) or not named[0].lower().endswith(DOC_EXT):
        return None
    if os.path.isabs(named[0]):
        return None
    rel = os.path.normpath(named[0])
    if rel == "." or rel.split(os.sep)[0] == "..":
        return None
    root = os.path.realpath(p.root)
    if os.path.realpath(os.path.join(root, rel)) != os.path.join(root, rel) or not os.path.isfile(os.path.join(root, rel)):
        return None  # the realpath differs when the file or any folder on the way is a link: not followed
    if os.path.lexists(os.path.join(path(b.id, project=p), "checks.json")) or not any(
            rel in (cmd or "") for _, cmd in b.verify_cmds()):
        return None  # a checks.json spec is the workspace's, and a file no check names is not the deliverable
    return rel


def _repo_ops_evidence(p, b, rel):
    """T-14827: an OPS close judged on the repo file itself: the same checks as a workspace output (its Read-back and Undo
    headings), and its digest bound to the close the way _repo_evidence binds the guides it reads."""
    import hashlib
    import json
    import shlex
    from sampo import core as c, deliverable as d
    output = os.path.join(os.path.realpath(p.root), rel)
    look = f"sampo check deliverable {shlex.quote(rel)}"
    sections = set()
    try:
        ok, _ = d.check(output, {"min_words": 1}, sections=sections)
        with open(output, "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
    except (d.DeliverableError, OSError, ValueError, TypeError, KeyError, RecursionError):
        raise c.PolicyError(f"OPS deliverable {rel} missing or invalid.", then=look) from None
    if not ok or not sections.intersection(("read-back", "readback", "read back")) or not sections.intersection(
            ("undo", "rollback", "roll back")):
        raise c.PolicyError("OPS deliverable needs a read-back of the observed state and undo steps "
                            "under Read-back and Undo headings.", then=look)
    digest = hashlib.sha256(json.dumps([p.slug, b.id, b.type, rel, sha]).encode()).hexdigest()
    return f"repo deliverable sha256 {sha} ({rel}) bound sha256 {digest}"


def finish_evidence(p, b):
    """T-10546. Read-only. Called before verification and again at the locked status change.
    Never expose a document, source value, private path or malformed spec in a close refusal.
    """
    import hashlib
    import json
    from sampo import core as c, deliverable as d

    if b.type == "MESSAGE":
        return _message_evidence(p, b)
    if b.type == "DOCUMENT" and (guides := _repo_guides(p, b)):  # T-1765: the guides are the deliverable
        return _repo_evidence(p, b, guides)
    if b.type == "OPS" and (b.meta.get("draft") or b.meta.get("approval")) and b.meta.get("approval") != "approved":
        raise c.PolicyError("OPS draft awaits approval. A report cannot authorize or perform the operation.")
    if b.type == "OPS" and (repo := _repo_ops_file(p, b)):  # T-14827: a repo file its own check names is the deliverable
        return _repo_ops_evidence(p, b, repo)
    try:
        output = _output(p, b, d.ANALYSIS_EXT if b.type == "ANALYSIS" else d.DOC_EXT)
        inputs = {}

        def observe(file):
            if file not in inputs:
                inputs[file] = _digest(p, b.id, file)

        checks = os.path.join(os.path.dirname(output), "checks.json")
        if os.path.lexists(checks):
            observe(checks)
            spec = d._load_spec(checks, output)
            if d._kind(output, spec) != ("DOCUMENT" if b.type == "OPS" else b.type):
                raise ValueError("wrong kind")
        elif b.type == "ANALYSIS":
            raise c.PolicyError("ANALYSIS deliverable needs checks.json with a CSV source and table cells")
        else:
            spec = {}
        if b.type in ("DOCUMENT", "OPS"):
            spec = dict(spec, min_words=max(1, spec.get("min_words", 0)))
        sections = set() if b.type == "OPS" else None
        ok, _ = d.check(output, spec, observe=observe, sections=sections)
        if sections is not None and (not sections.intersection(("read-back", "readback", "read back"))
                                     or not sections.intersection(("undo", "rollback", "roll back"))):
            raise c.PolicyError("OPS deliverable needs a read-back of the observed state and undo steps "
                                "under Read-back and Undo headings.")
        if not ok:
            raise ValueError("deliverable check failed")
        sha = inputs.pop(os.path.realpath(output))
        ws = path(b.id, project=p)
        sources = sorted((os.path.relpath(f, ws), checksum) for f, checksum in inputs.items())
        bound = [p.slug, b.id, b.type, os.path.relpath(output, ws), sources]
        digest = hashlib.sha256(json.dumps(bound).encode()).hexdigest()
        return f"output sha256 {sha}, sources sha256 {digest}"
    except (d.DeliverableError, OSError, ValueError, TypeError, KeyError, RecursionError):
        copy = (f" A file outside the task workspace is read only from there: copy it into {path(b.id, project=p)}."
                if b.type == "OPS" else "")  # T-14827: the workspace is where an OPS output is read from
        raise c.PolicyError(f"{b.type} deliverable missing or invalid. Check the scoped file or a single output "
                            f"in the task workspace with sampo check deliverable FILE --spec checks.json.{copy}") from None
