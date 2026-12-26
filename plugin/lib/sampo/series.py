"""T-14745: turn reviewed, pinned local bundles into exact edits without changing the destination."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

from sampo import core as c


_MIB = 1024 * 1024
_MAX_COMMITS = 512


def _need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _unique(pairs):
    obj = dict(pairs)
    _need(len(obj) == len(pairs), "duplicate manifest key")
    return obj


@contextmanager
def _file(path, limit):
    # Avoid opening a pipe for reading or following a link to a different bundle.
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(fd)
        _need(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit, "expected a bounded, regular file")
        yield f
        after = os.fstat(fd)
        _need((info.st_size, info.st_mtime_ns) == (after.st_size, after.st_mtime_ns), "input changed while reading")


def _path(name):
    _need(isinstance(name, str) and name.isprintable() and not name.startswith("-") and "\\" not in name
          and ":" not in name and all(p and p == p.strip() and p.casefold() not in (".", "..", ".git")
                                      for p in name.split("/")), "unsafe or noncanonical path")
    return name


def _id(text):
    _need(isinstance(text, str) and re.fullmatch("[0-9a-f]{40}", text), "expected a full lowercase object ID")
    return text


def _identity(raw, parent):
    head, sep, message = raw.decode("utf-8").partition("\n\n")
    _need(sep and "\0" not in head + message, "invalid commit text")
    _need(message.strip() and "\r" not in message, "empty or carriage-return commit message")
    rows = head.split("\n")
    _need([r for r in rows if r.startswith("parent ")] == ["parent " + parent],
          "expected a linear range from the supplied base without merges")
    authors = [r for r in rows if r.startswith("author ")]
    pattern = r"author ([^<>\x00-\x1f]+ <[^<>\x00-\x20]+>) ([0-9]+ [+-](?:[01][0-9]|2[0-3])[0-5][0-9])"
    match = len(authors) == 1 and re.fullmatch(pattern, authors[0])
    _need(match, "invalid commit author")
    return match[1], match[2], message


class _Replay:
    def __init__(self, root, scratch, base):
        self.scratch = scratch
        self.deadline = time.monotonic() + 300
        self.text = {}
        self.remaining = 384 * _MIB
        self.bundle_bytes = 512 * _MIB
        self.env = dict(PATH=os.environ.get("PATH", os.defpath), HOME=scratch, LC_ALL="C",
                        GIT_CONFIG_NOSYSTEM="1", GIT_ATTR_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1",
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="",
                        GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
        objects = self.git("rev-parse", "--path-format=absolute", "--git-path", "objects", cwd=root).rstrip(b"\n")
        _need(objects.startswith(b"/") and b"\n" not in objects, "cannot locate the destination object store")
        self.git("init", "-q", "--bare", "--template=")
        (Path(scratch) / "objects/info/alternates").write_bytes(objects + b"\n")
        self.env["GIT_INDEX_FILE"] = os.path.join(scratch, "index")
        _need(self.git("cat-file", "-t", base) == b"commit\n", "destination base must be a commit")
        # A thin bundle's prerequisites must be reachable from a private ref during unbundle.
        self.git("update-ref", "refs/heads/start", base)
        self.git("read-tree", base)
        self.tree = base

    def git(self, *args, data=None, stdin=None, cwd=None, limit=_MIB):
        wait = min(60, self.deadline - time.monotonic())
        _need(wait > 0, "preflight deadline reached")
        with tempfile.TemporaryFile(dir=self.scratch) as out:
            proc = subprocess.run(["git", "--literal-pathspecs", "-c", "core.hooksPath=/dev/null", *args],
                                  cwd=cwd or self.scratch, env=self.env, input=data, stdin=stdin, timeout=wait,
                                  stdout=out, stderr=subprocess.DEVNULL)
            _need(proc.returncode == 0, f"git {args[0]} refused the reviewed input")
            _need(out.tell() <= limit, f"git {args[0]} output exceeds preflight size limit")
            out.seek(0)
            return out.read()

    def commits(self, folder, group, number, remaining):
        _need(isinstance(group, dict) and group.keys() == {"bundle", "base", "tip", "tree"}, "invalid group fields")
        base, tip = _id(group["base"]), _id(group["tip"])
        _id(group["tree"])
        name = _path(group["bundle"])
        _need("/" not in name, "bundle must be a filename beside the manifest")
        with _file(folder / name, min(self.bundle_bytes, 256 * _MIB)) as bundle:
            self.bundle_bytes -= os.fstat(bundle.fileno()).st_size
            advertised = self.git("bundle", "unbundle", "-", stdin=bundle)
        _need(any(line.startswith(tip.encode() + b" ") for line in advertised.splitlines()), "tip not advertised by bundle")
        for sha in (base, tip):
            _need(self.git("cat-file", "-t", sha) == b"commit\n", "base and tip must be commits")
        commits = self.git("rev-list", "--reverse", f"--max-count={remaining + 1}", base + ".." + tip).decode().splitlines()
        _need(commits and len(commits) <= remaining and commits[-1] == tip, "empty or oversized commit range")
        self.git("update-ref", f"refs/heads/review-{number}", tip)
        return commits

    def blob(self, sha):
        if sha not in self.text:
            limit = min(8 * _MIB, self.remaining)
            _need(int(self.git("cat-file", "-s", sha)) <= limit, "changed blob exceeds size limit")
            raw = self.git("cat-file", "blob", sha, limit=limit)
            _need(b"\0" not in raw, "binary changes are unsupported")
            self.text[sha] = raw.decode("utf-8")
            self.remaining -= sys.getsizeof(self.text[sha])
            _need(self.remaining >= 0, "series exceeds text limit")
        return self.text[sha]

    def changes(self, old, new):
        rows = self.git("diff-tree", "--no-commit-id", "-r", "--raw", "--no-abbrev", "--no-renames",
                        "-z", old, new, "--").decode("utf-8").split("\0")
        _need(rows[-1] == "" and 3 <= len(rows) <= 513 and len(rows) % 2, "empty or oversized change")
        modes, files = {}, {}
        for header, name in zip(rows[::2], rows[1::2]):
            mode, after, left, right, status = header[1:].split()
            added = status == "A" and mode == "000000" and after == "100644"
            _need(added or (status == "M" and mode == after and mode in ("100644", "100755")),
                  "expected a same-mode regular edit or a non-executable new file")
            _need(_path(name) not in modes, "duplicate changed path")
            _need(not {".gitattributes", ".githooks"}.intersection(name.casefold().split("/")),
                  "review .gitattributes and .githooks changes separately")
            modes[name] = (mode, after)
            files[name] = (None if added else self.blob(left), self.blob(right))
        return modes, files

    def step(self, parent, sha):
        author, date, message = _identity(self.git("cat-file", "commit", sha), parent)
        self.remaining -= sys.getsizeof(author) + sys.getsizeof(date) + sys.getsizeof(message)
        _need(self.remaining >= 0, "series exceeds text limit")
        source, _ = self.changes(parent, sha)
        diff = self.git("diff-tree", "--no-commit-id", "-r", "-p", "--no-renames", "--no-ext-diff",
                        "--no-textconv", "--full-index", parent, sha, "--", limit=32 * _MIB)
        # Never rewrite reviewed bytes. Only inspect added lines, since the original
        # source may already include examples of local paths and host addresses.
        added = "\n".join(line[1:] for line in diff.decode("utf-8").split("\n") if line.startswith("+"))
        outgoing = "\n".join((author, message, added))
        _need(c.redact_local(outgoing) == outgoing, "private text in reviewed additions or commit metadata")
        self.git("apply", "--cached", "--whitespace=nowarn", "-", data=diff)
        tree = self.git("write-tree").decode().strip()
        # Previous groups can modify other hunks in this file. The edit must preserve their text.
        applied, files = self.changes(self.tree, tree)
        _need(applied == source, "cumulative file paths or modes changed")
        self.tree = tree
        return dict(source=sha, tree=tree, author=author, date=date, message=message, files=files)


def read_series(root, manifest):
    """Validate the entire reviewed series before returning any edits. The caller owns branch and resume checks."""
    where = "manifest"
    try:
        path = Path(manifest)
        with _file(path, _MIB) as f:
            raw = f.read(_MIB + 1)
        plan = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
        _need(isinstance(plan, dict) and plan.keys() == {"base", "branch", "groups"}, "invalid manifest fields")
        base, branch, groups = _id(plan["base"]), plan["branch"], plan["groups"]
        _need(isinstance(branch, str) and branch.isprintable() and branch not in ("", "HEAD", "@")
              and not branch.startswith(("refs/", "-")),
              "expected a short branch name")
        _need(isinstance(groups, list) and 1 <= len(groups) <= 128, "expected 1 to 128 groups")
        commits = []
        with tempfile.TemporaryDirectory(prefix="sampo-series-") as scratch:
            replay = _Replay(root, scratch, base)
            replay.git("check-ref-format", "refs/heads/" + branch)
            for i, group in enumerate(groups, 1):
                where = f"group {i}"
                ordered = replay.commits(path.parent, group, i, _MAX_COMMITS - len(commits))
                parent = group["base"]
                for j, sha in enumerate(ordered, 1):
                    where = f"group {i} commit {j}"
                    commits.append(replay.step(parent, sha))
                    parent = sha
                _need(replay.tree == group["tree"], "cumulative tree differs from the reviewed tree")
        return dict(digest=hashlib.sha256(raw).hexdigest(), base=base, branch=branch, commits=commits)
    except (OSError, ValueError, TypeError, RecursionError, subprocess.SubprocessError) as exc:
        raise c.PolicyError(f"series {where}: {exc}") from exc
