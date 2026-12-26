"""T-2746: fm migrate moves the Sampo home and its siblings (foreman.draft, .evolve, .lanes) to the sampo names, once.

Each folder is renamed (never copied), and a symlink is left at the old path so every absolute path in settings, links
and worktree gitdir files still resolves. The record is backed up first and a manifest (with a hash of each tree) is
written beside the folders, outside them, so --undo can restore the old layout and prove it byte for byte. The steps
are decided from what is on disk, not from a counter, so a run killed anywhere resumes on the next one."""
import hashlib
import json
import os
import re
import tempfile

from sampo import core as c

SUFFIXES = ("", ".draft", ".evolve", ".lanes")
MANIFEST, BACKUP = "sampo-migrate.json", "sampo-migrate-backup.tar.gz"


def tree_hash(path):
    """sha256 over every entry's relative path, kind and content (a symlink by its target); the same wherever the
    folder sits. ponytail: reads every byte, so a 3 GB home takes seconds; sample if it ever matters."""
    h = hashlib.sha256()
    for dp, dns, fns in os.walk(path):
        dns.sort()
        for n in sorted(fns + [d for d in dns if os.path.islink(os.path.join(dp, d))]):
            full = os.path.join(dp, n)
            h.update(os.path.relpath(full, path).encode() + b"\0")
            if os.path.islink(full):
                h.update(b"L" + os.readlink(full).encode() + b"\0")
                continue
            h.update(b"F")
            try:
                with open(full, "rb") as f:
                    for blk in iter(lambda: f.read(1 << 20), b""):
                        h.update(blk)
            except OSError:
                h.update(b"unreadable")
    return h.hexdigest()


def _parent():
    h = c.foreman_home()
    h = os.path.abspath(os.path.expanduser(h))
    if os.path.basename(h) not in ("foreman", "sampo"):
        raise ValueError(f"{h} isn't named foreman or sampo; this only moves the standard layout")
    return os.path.dirname(h)


def _link(old, new):
    os.symlink(new, old)


def _write(path, data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".mig-")
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)


def _is_link_to(p, target):
    return os.path.islink(p) and os.path.realpath(p) == os.path.realpath(target)


def _pairs(parent):
    """Only Sampo's folders and their exact Claude Code keys. Similar names may be unrelated projects."""
    projects = os.path.join(parent, "projects")
    for suffix in SUFFIXES:
        old, new = (os.path.join(parent, name + suffix) for name in ("foreman", "sampo"))
        yield old, new
        if os.path.isdir(projects) and os.path.realpath(projects) == projects:
            key, target = (os.path.join(projects, re.sub("[^A-Za-z0-9]", "-", p)) for p in (old, new))
            yield key, target


def _pointer_paths(parent):
    from sampo import pluginmove, serve
    for name in (*pluginmove.FILES, "settings.local.json", "CLAUDE.md"):
        yield os.path.join(parent, name)
    units = serve.unit_dir()  # The same XDG config root as the installer.
    if os.path.isabs(units) and os.path.isdir(units) and os.path.realpath(units) == units:
        for name in sorted(os.listdir(units)):
            if name.endswith((".service", ".timer")):
                yield os.path.join(units, name)


def _rewrite(parent, raw):
    roots = [parent]
    if parent == os.path.dirname(c._default_home()):
        roots.extend(("~/.claude", "$HOME/.claude", "${HOME}/.claude"))
    prefixes = b"|".join(re.escape(os.fsencode(p)) for p in roots)
    match = rb"(?<![\w./-])(" + prefixes + rb")/foreman(?=(?:\.(?:lanes|draft|evolve))?(?:$|[/\s'\x22\x60),:;]))"
    return re.sub(match, rb"\1/sampo", raw)


def _read_pointer(path):
    if os.path.realpath(path) != path or not os.path.isfile(path) or os.stat(path).st_nlink != 1:
        raise ValueError(f"expected a regular file without links at {path}")
    with open(path, "rb") as f:
        return f.read()


def _prepare_pointers(parent, dry):
    rows, folder = [], None
    for path in _pointer_paths(parent):
        if not os.path.lexists(path) or os.path.realpath(path) != path:
            continue
        raw = _read_pointer(path)
        new = _rewrite(parent, raw)
        if raw == new:
            continue
        row = {"path": path, "hash": hashlib.sha256(raw).hexdigest(), "new_hash": hashlib.sha256(new).hexdigest()}
        if not dry:
            folder = folder or tempfile.mkdtemp(dir=parent, prefix="sampo-migrate-pointers-")
            row["backup"] = os.path.join(folder, str(len(rows)))
            c.write_atomic(row["backup"], raw, mode=0o600)
        rows.append(row)
    return rows


def _replacements(parent, man, undo=False):
    """Preflight every byte before moving any folder. A retry may find either side of a completed write."""
    known = set(_pointer_paths(parent))
    changes = []
    for row in man.get("pointers", ()):
        path, backup = row["path"], row["backup"]
        if path not in known or os.path.dirname(os.path.dirname(backup)) != parent or not os.path.basename(
                os.path.dirname(backup)).startswith("sampo-migrate-pointers-"):
            raise ValueError("unexpected path in migration manifest")
        raw = _read_pointer(backup)
        new = _rewrite(parent, raw)
        if hashlib.sha256(raw).hexdigest() != row["hash"] or hashlib.sha256(new).hexdigest() != row["new_hash"]:
            raise ValueError(f"migration backup changed for {path}")
        current = _read_pointer(path)
        if current not in (raw, new):
            raise ValueError(f"{path} has changed since migration planning. Reconcile it with {backup} before retrying.")
        wanted = raw if undo else new
        if current != wanted:
            changes.append((path, current, wanted))
    return changes


def _replace_pointers(changes):
    for path, before, after in changes:
        if _read_pointer(path) != before:
            raise ValueError(f"{path} changed during migration. Review it before retrying.")
        c.write_atomic(path, after, mode=0o600)


def _plan(parent, man=None):
    rows = []
    pairs = list(_pairs(parent))
    if man:
        recorded = [(row["old"], row["new"]) for row in man["folders"]]
        if man.get("parent") != parent or not set(recorded).issubset(pairs):
            raise ValueError("unexpected folder in migration manifest")
        pairs = recorded
    for old, new in pairs:
        if _is_link_to(old, new) and os.path.isdir(new) and not os.path.islink(new):
            if man:  # undo never owns a link an earlier installer left behind
                rows.append((old, new, "linked"))
        elif os.path.isdir(new) and not os.path.islink(new) and not os.path.lexists(old):
            if not man:  # an existing Sampo install is not a half-moved Foreman home
                continue
            rows.append((old, new, "moved"))  # killed between the rename and the symlink
        elif os.path.isdir(old) and not os.path.islink(old) and not os.path.lexists(new):
            rows.append((old, new, "todo"))
        elif man or os.path.lexists(old) or os.path.lexists(new):
            raise ValueError(f"{old} and {new} are both in the way (not a plain folder with a free sampo name); "
                             "nothing was changed")
    return rows


def _identity(parent):
    """Only the install checkout's own project changes path. Other projects keep their state and slug."""
    old, new = (os.path.join(parent, name) for name in ("foreman", "sampo"))
    projects = os.path.join(old, "state", "projects")
    slug = c.slug_for(old)
    path = os.path.join(projects, slug, "meta.json")
    if not os.path.isfile(path):
        return None
    if json.loads(_read_pointer(path)).get("path") != old or os.path.realpath(projects) != projects:
        raise ValueError("the install project's path does not match its state")
    if any(other != slug and os.path.exists(os.path.join(projects, other, "meta.json"))
           for other in (c.slug_for(new), c.natural_slug(new))):
        raise ValueError(f"{new} already has a project of its own")
    aliases = os.path.join(old, c.SLUG_ALIASES)
    original = _read_pointer(aliases).decode() if os.path.lexists(aliases) else None
    if original is not None and json.loads(original) != c._slug_aliases():
        raise ValueError("unexpected slug aliases, resolve them before migrating")
    return {"slug": slug, "aliases": original}


def _sync_identity(parent, identity, undo=False):
    if not identity:
        return
    old, new = (os.path.join(parent, name) for name in ("foreman", "sampo"))
    # A resumed move may already have renamed the home. Its metadata was written before the rename.
    if not os.path.isdir(old) or os.path.islink(old):
        return
    slug = identity["slug"]
    prior = identity["aliases"]
    before = json.loads(prior) if prior is not None else {}
    # On undo an explicit SAMPO_HOME may still name the new folder we just moved back.
    projects = os.path.join(old, "state", "projects")
    if (not c._SLUG_SHAPE.fullmatch(slug) or slug != before.get(old, c.natural_slug(old))
            or (not undo and os.path.realpath(c.projects_dir()) != projects)):
        raise ValueError("unexpected project state root during migration")
    project = c.Project(slug, old, os.path.join(projects, slug))
    if os.path.realpath(project.dir) != project.dir or not os.path.isdir(project.dir):
        raise ValueError("missing project state after migration")
    aliases = os.path.join(old, c.SLUG_ALIASES)
    after = {**before, new: slug}
    with c.lock(project.dir):
        meta = json.loads(_read_pointer(os.path.join(project.dir, "meta.json")))
        if meta.get("path") not in (old, new):
            raise ValueError(f"project {slug} moved again, check its path")
        current = json.loads(_read_pointer(aliases)) if os.path.lexists(aliases) else {}
        if current not in (before, after):
            raise ValueError("project aliases changed, review them before retrying")
        if undo:
            if prior is not None:
                c.write_atomic(aliases, prior, mode=0o600)
            elif current == after:
                os.unlink(aliases)
        elif current != after:
            c.pin_slug(old, new)
        meta["path"] = old if undo else new
        c.write_meta(project, meta)


def migrate(undo=False, dry=False):
    parent = _parent()
    mpath = os.path.join(parent, MANIFEST)
    man = None
    if os.path.isfile(mpath):
        with open(mpath) as f:
            man = json.load(f)
    if undo:
        return _undo(parent, mpath, man, dry)
    if man and man.get("status") == "done":
        return {"status": "done", "manifest": mpath, "changed": False}
    if man and man.get("status") == "undone":
        man = None
    rows = _plan(parent, man)
    if not rows or (not man and not any(o == os.path.join(parent, "foreman") for o, _, _ in rows)):
        raise ValueError(f"no foreman home under {parent} to move")
    identity = man.get("identity") if man else _identity(parent)
    pointers = man.get("pointers", []) if man else _prepare_pointers(parent, dry)
    if dry:
        return {"status": "plan", "steps": [{"old": o, "new": n, "state": s} for o, n, s in rows] + [
            {"old": row["path"], "new": row["path"], "state": "rewrite"} for row in pointers]}
    if not man:  # first run: back up, hash, then write the manifest before any rename
        _backup(os.path.join(parent, BACKUP))
        man = {"status": "moving", "parent": parent, "pointers": pointers, "identity": identity,
               "folders": [{"old": o, "new": n, "hash": tree_hash(o if s == "todo" else n)} for o, n, s in rows]}
        _write(mpath, man)
    changes = _replacements(parent, man)
    _sync_identity(parent, identity)
    for o, n, s in rows:
        try:
            if s == "todo":
                os.rename(o, n)
            if s != "linked":
                _link(o, n)
        except OSError as e:
            raise ValueError(f"couldn't move {o}: {e} (a mount point or another filesystem isn't moved by copying)") from e
    _replace_pointers(changes)
    man["status"] = "done"
    _write(mpath, man)
    return {"status": "done", "manifest": mpath, "changed": True}


def _backup(path):
    from sampo import rollback
    if not os.path.isdir(c.projects_dir()):
        _write(path + ".none", {})  # nothing to back up: say so rather than leave a missing file
        return
    rollback._tar_record(path)


def _undo(parent, mpath, man, dry):
    if not man or man.get("status") not in ("done", "moving"):
        raise ValueError("nothing to undo: no migration manifest, or it is already undone")
    _plan(parent, man)  # validate every destination before the first restore
    changes = _replacements(parent, man, undo=True)
    if dry:
        return {"status": "plan", "steps": [{"old": f["old"], "new": f["new"], "state": "undo"} for f in man["folders"]]
                + [{"old": path, "new": path, "state": "restore"} for path, _, _ in changes]}
    _replace_pointers(changes)
    for f in man["folders"]:
        o, n = f["old"], f["new"]
        if _is_link_to(o, n):
            os.unlink(o)
        if os.path.isdir(n) and not os.path.lexists(o):
            os.rename(n, o)
    _sync_identity(parent, man.get("identity"), undo=True)
    man["status"] = "undone"  # recorded first: a used home (state written since the move) must not strand the undo
    _write(mpath, man)
    bad = [f["old"] for f in man["folders"] if not os.path.isdir(f["old"]) or tree_hash(f["old"]) != f["hash"]]
    r = {"status": "undone", "manifest": mpath, "changed": True}
    if bad:
        r["warning"] = f"moved back, but these differ from the hashes in the manifest: {', '.join(bad)}"
    return r


def render(r):
    if r["status"] == "plan":
        return "\n".join(f"  {x['state']:<6} {x['old']} -> {x['new']}" for x in r["steps"]) + "\n(dry run: nothing changed)"
    if r["status"] == "undone":
        if r.get("warning"):
            return f"undone: the old layout is back ({r['manifest']})\nwarning: {r['warning']}"
        return f"undone: the old layout is back and matches the manifest ({r['manifest']})"
    return (f"migrated: home and siblings now live under the sampo names, symlinks at the old paths ({r['manifest']})"
            if r["changed"] else "already migrated; nothing changed")


def cmd_migrate(args):
    from sampo import cli
    # T-2746: moving the operator's home or rewriting plugin registrations (including undo) is terminal-only.
    if not args.dry_run and (c.harness() != "unknown" or c.headless() or c.headless_pilot() or os.environ.get("CODEX_THREAD_ID")):
        raise cli.UsageError("sampo migrate changes your installation. Please run it yourself in a terminal. "
                             "Use --dry-run to preview the steps in this session.")
    run, show = migrate, render
    if getattr(args, "what", "home") == "plugins":  # T-3707: Claude Code's plugin ids, not the folders
        from sampo import pluginmove
        run, show = pluginmove.migrate, pluginmove.render
    try:
        r = run(args.undo, args.dry_run)
    except (OSError, ValueError) as e:
        raise cli.UsageError(str(e)) from None
    cli.out(args, r, show(r))
    return 0
