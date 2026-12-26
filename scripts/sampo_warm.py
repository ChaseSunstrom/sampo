"""Refresh only changed Sampo modules after a local integration. Read-only unless --apply is given."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import py_compile
import re
import stat
import subprocess


def git(root, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", root, *args], timeout=30)


def changed(root, base):
    if not re.fullmatch(r"[0-9a-f]{7,64}", base):
        raise ValueError("expected the previous commit ID")
    head = git(root, "rev-parse", "--verify", "HEAD").strip().decode("ascii")
    parent = git(root, "rev-parse", "--verify", base + "^{commit}").strip().decode("ascii")
    git(root, "merge-base", "--is-ancestor", parent, head)
    diff = git(root, "diff", "--no-renames", "--no-ext-diff", "--diff-filter=AMT", "--raw",
               "--no-abbrev", "-z", parent, head, "--", "plugin/lib")
    fields = diff.split(b"\0")[:-1]
    for record, name in zip(fields[::2], fields[1::2], strict=True):
        if not name.endswith(b".py"):
            continue
        _, mode, _, expected, _ = record.split()
        src = root / os.fsdecode(name)
        if mode not in (b"100644", b"100755") or src.resolve() != src or not src.is_file():
            raise ValueError("expected an ordinary tracked source file")
        dst = Path(importlib.util.cache_from_source(str(src), optimization=""))
        if dst.parent != src.parent / "__pycache__" or dst.resolve() != dst:
            raise ValueError("unexpected bytecode path")
        if dst.parent.exists():
            info = dst.parent.stat()
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o022:
                raise ValueError("untrusted cache folder")
        if dst.exists():
            info = dst.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
                raise ValueError("unexpected cache file")
            with dst.open("rb") as existing:
                if existing.read(4) != importlib.util.MAGIC_NUMBER:
                    raise ValueError("unrecognized cache contents")
        data = src.read_bytes()
        digest = hashlib.sha1 if len(expected) == 40 else hashlib.sha256
        if digest(b"blob %d\0" % len(data) + data).hexdigest().encode() != expected:
            raise ValueError("working source differs from the integrated revision")
        yield src, dst, importlib.util.source_hash(data)


def refresh(root, base, apply=False):
    # Validate the entire selection before writing. Import none of the selected modules.
    selected = list(changed(root, base))
    if not apply:
        return {"selected": len(selected), "compiled": 0}
    for src, dst, signature in selected:
        py_compile.compile(str(src), cfile=str(dst), optimize=0, doraise=True,
                           invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
        with dst.open("rb") as cache:
            if cache.read(16) != importlib.util.MAGIC_NUMBER + (3).to_bytes(4, "little") + signature:
                raise ValueError("source changed during compilation")
    return {"selected": len(selected), "compiled": len(selected)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="commit ID of the previous build")
    parser.add_argument("--apply", action="store_true", help="write checked-hash bytecode beside clean sources")
    args = parser.parse_args()
    try:
        print(json.dumps(refresh(Path(__file__).resolve().parents[1], args.base, args.apply)))
    except (ValueError, OSError, subprocess.SubprocessError, py_compile.PyCompileError) as exc:
        parser.error(str(exc))
