"""tree-compare: two folders compared by relative path and SHA-256 content hash: files on one side only, files whose bytes differ."""
import hashlib

from cardkit import emit, fail, read_input

CAP = 100  # rows each list keeps; the rest are counted in omitted
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache", ".ruff_cache",
        ".fm-scratch", ".DS_Store"}  # cache, VCS and tool names left out at any depth


def tree(folder, files):
    """{relative path under folder: its path in the worktree} for the files that are not under a skipped name."""
    pre = folder + "/"
    out = {}
    for f in files:
        if not f.startswith(pre):
            continue
        rel = f[len(pre):]
        if not any(part in SKIP for part in rel.split("/")):
            out[rel] = f
    return out


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


inp = read_input()
a, b, files = inp["inputs"]["a"], inp["inputs"]["b"], inp["files"]
for name, value in (("a", a), ("b", b)):
    if any(ch in value for ch in "*?["):
        fail(f"{name} {value!r} is a pattern; name one folder, such as dir1")
A, B = tree(a, files), tree(b, files)
for name, value, got in (("a", a, A), ("b", b, B)):
    if not got:
        fail(f"{name} {value!r} has no files here: it is missing, empty, or holds only skipped names")
only_a = sorted(set(A) - set(B))
only_b = sorted(set(B) - set(A))
same, differ = 0, []
for rel in sorted(set(A) & set(B)):
    ha, hb = digest(A[rel]), digest(B[rel])
    if ha == hb:
        same += 1
    else:
        differ.append({"path": rel, "a_sha256": ha, "b_sha256": hb})
emit({
    "a": a, "b": b, "files_a": len(A), "files_b": len(B), "same": same,
    "only_a": only_a[:CAP], "only_b": only_b[:CAP], "differ": differ[:CAP],
    "omitted": {"only_a": max(0, len(only_a) - CAP), "only_b": max(0, len(only_b) - CAP),
                "differ": max(0, len(differ) - CAP)},
    "skipped_names": sorted(SKIP),
})
