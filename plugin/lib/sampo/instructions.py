"""K04 (recurrence batch 6, T-14456): the instruction stack keeps versions, and one command puts a version back.

The stack loads before a prompt and most of it is outside git: the plugin's rules file and problem-solving skill (git
has them too, but a revert should not need git), the user's CLAUDE.md, and the project's memory index. A version holds
each present file's sha256, the file's real path, and the project it was taken for; the bytes are kept once under
objects/, named by their sha256. A version is taken only when a file's content differs from the newest version.

Review hardening (T-14456): the memory key is per project ("memory:<folder>"), so one project's index is never written
into another's; revert refuses an entry whose recorded path is not the current one; each object is read without
following a link and must hash to its own name, else nothing is written; a sha that is not 64 hex digits is refused; the
store and its objects folder must not be symlinks. Revert writes only with apply=True, takes a version of the stack as
it stands first, and a dry run shows the diff of each file it would change.

Versions live in the machine's state (not in a repo); the verb `sampo instructions` names them.
"""
import difflib
import hashlib
import json
import os
import re

from sampo import core as c

SHA = re.compile(r"[0-9a-f]{64}")


def _sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def _store_checked(store):
    """A store or its objects folder that is a symlink is refused: a link there could send a version elsewhere."""
    for d in (store, os.path.join(store, "objects")):
        if os.path.islink(d):
            raise ValueError(f"{d} is a symlink: the instruction versions folder must be a real folder")


def stack():
    """The files that make up the instruction stack, key -> path, only the ones that exist: the plugin's rules file and
    problem-solving skill, the user's CLAUDE.md, and this project's memory index under its own key."""
    claude = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    root = c.git_root(os.getcwd()) or os.path.realpath(os.getcwd())
    folder = re.sub(r"[^A-Za-z0-9]", "-", root)
    cand = {"rules": c.rules_path(c.PLUGIN_ROOT),
            "skill": os.path.join(c.PLUGIN_ROOT, "skills", "problem-solving", "SKILL.md"),
            "claude": os.path.join(claude, "CLAUDE.md"),
            "memory:" + folder: os.path.join(claude, "projects", folder, "memory", "MEMORY.md")}
    return {k: v for k, v in cand.items() if os.path.isfile(v)}


def versions(store):
    """The versions, newest first: [{"id", "at", "project", "files": {key: sha}, "paths": {key: path}}]."""
    out = []
    try:
        with open(os.path.join(store, "versions.jsonl"), encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):  # valid JSON that is no version (a number, a list) is skipped, not read as one
                    out.append(row)
    except OSError:
        pass
    return list(reversed(out))


def _find(store, vid):
    for v in versions(store):
        if v.get("id") == vid:
            return v
    raise KeyError(f"no instruction version {vid!r}: sampo instructions log lists them")


def _write_object(path, data):
    """One object, written through a temp file and a rename (c.write_atomic): a planted link at its name is replaced,
    never written through."""
    c.write_atomic(path, data.decode("utf-8"))


def snapshot(store, files, project=""):
    """A new version of the files (key -> path) when one differs from the newest version, else None."""
    _store_checked(store)
    now, paths, blobs = {}, {}, {}
    for key, path in files.items():
        if not os.path.isfile(path):
            continue
        data = _read(path)
        data.decode("utf-8")  # a file that is not text is not an instruction: refused before any write
        sha = _sha_bytes(data)
        now[key], paths[key], blobs[sha] = sha, os.path.abspath(path), data
    if not now:
        return None
    vs = versions(store)
    if vs and vs[0].get("files") == now:
        return None
    obj = os.path.join(store, "objects")
    os.makedirs(obj, exist_ok=True)
    _store_checked(store)
    for sha, data in blobs.items():
        dst = os.path.join(obj, sha)
        if not os.path.lexists(dst):
            _write_object(dst, data)
    rec = {"id": _sha_bytes((json.dumps(now, sort_keys=True) + c.now()).encode())[:10], "at": c.now(),
           "project": project, "files": now, "paths": paths}
    c.append_line(os.path.join(store, "versions.jsonl"), json.dumps(rec) + "\n", nofollow=True)
    return rec


def _read_object(store, sha):
    """The bytes of one object, read without following a link, and checked to hash to its own name."""
    if not isinstance(sha, str) or not SHA.fullmatch(sha):
        raise ValueError(f"a version names a file by {str(sha)[:40]!r}: not a sha256, refused, nothing written")
    try:
        fd = os.open(os.path.join(store, "objects", sha), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError as e:
        raise ValueError(f"object {sha[:12]} cannot be read as a plain file ({e.strerror}): refused, nothing written")
    with os.fdopen(fd, "rb") as f:
        data = f.read()
    if _sha_bytes(data) != sha:
        raise ValueError(f"object {sha[:12]} no longer hashes to its name: refused, nothing written")
    return data


def _diff(key, cur, data):
    a = (cur or b"").decode("utf-8", "replace").splitlines(keepends=True)
    b = data.decode("utf-8").splitlines(keepends=True)
    return "".join(difflib.unified_diff(a, b, fromfile=f"{key} (now)", tofile=f"{key} (version)"))


def plan(store, vid, files):
    """What revert would do, as entries {key, status, path, project, diff, why}: "changed" (its content differs now),
    "refused" (the version saved this key from another path). A key the current stack lacks is not listed."""
    _store_checked(store)
    v = _find(store, vid)
    out = []
    for key, sha in sorted((v.get("files") or {}).items()):
        if key not in files:
            continue
        path, saved = files[key], (v.get("paths") or {}).get(key)
        if saved and os.path.abspath(path) != saved:
            out.append({"key": key, "status": "refused", "path": path, "project": v.get("project", ""), "diff": "",
                        "why": f"the version saved it from {saved}, not from {os.path.abspath(path)}"})
            continue
        data = _read_object(store, sha)
        cur = _read(path) if os.path.isfile(path) else None
        if cur != data:
            out.append({"key": key, "status": "changed", "path": path, "project": v.get("project", ""),
                        "diff": _diff(key, cur, data), "why": ""})
    return out


def revert(store, vid, files, apply=False, project=""):
    """plan(), and with apply=True the changed files are written: first a version of the stack as it stands, so the
    revert can itself be reverted. Refused entries and a failed check write nothing."""
    entries = plan(store, vid, files)
    if apply and any(e["status"] == "changed" for e in entries):
        snapshot(store, files, project=project)
        v = _find(store, vid)
        for e in entries:
            if e["status"] == "changed":
                # T-14456: a stack file that is a link (CLAUDE.md into a dotfiles repo) is written where it points: the link stays
                _write_object(os.path.realpath(e["path"]), _read_object(store, v["files"][e["key"]]))
    return entries


def cmd_instructions(args):
    """`sampo instructions [log|snap|revert ID [--apply]]` (K04, T-14456): the stack's versions, each named with its
    project. log lists them newest first; snap takes one when something changed; revert shows the diff of what it would
    change, and writes only with --apply (the user's CLAUDE.md and memory are written only by that explicit run)."""
    from sampo import cli
    p = c.find_project(os.getcwd(), create=False)
    project = p.slug if p else ""
    store = os.path.join(c.state_dir(), "instructions")
    try:
        if args.action == "snap":
            rec = snapshot(store, stack(), project=project)
            text = (f"Version {rec['id']} taken for {project or 'no project'}: {', '.join(sorted(rec['files']))}."
                    if rec else "No change since the newest version.")
            return cli.out(args, rec or {}, text)
        if args.action == "revert":
            if not args.id:
                raise cli.UsageError("sampo instructions revert ID [--apply]: a version id from sampo instructions log")
            entries = revert(store, args.id, stack(), apply=args.apply, project=project)
            lines = []
            for e in entries:
                if e["status"] == "refused":
                    lines.append(f"refused {e['key']} ({e['project'] or 'no project'}): {e['why']}")
                    continue
                lines.append(f"{'wrote' if args.apply else 'would write'} {e['key']} ({e['project'] or 'no project'}) "
                             f"at {e['path']}" + ("" if args.apply else " (a dry run: add --apply)"))
                if e["diff"]:
                    lines.append(e["diff"].rstrip("\n"))
            text = "\n".join(lines) or "Nothing differs from that version."
            return cli.out(args, {"entries": [{k: v for k, v in e.items() if k != "diff"} for e in entries],
                                  "applied": bool(args.apply)}, text)
    except (KeyError, ValueError, OSError) as e:
        raise cli.UsageError(str(e.args[0]) if e.args else str(e))
    vs = versions(store)[:20]
    text = "\n".join(f"{v['id']}  {v['at']}  {v.get('project') or 'no project'}  {', '.join(sorted(v['files']))}"
                     for v in vs) or "No instruction versions yet: sampo instructions snap"
    return cli.out(args, vs, text)
