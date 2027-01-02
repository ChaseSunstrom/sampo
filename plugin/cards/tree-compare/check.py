"""tree-compare's checker: the sides, the counts and each hash are recomputed from the folders' bytes here."""
import hashlib

from cardkit import fail, read_input

CAP = 100  # the same bound as gen.py
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache", ".ruff_cache",
        ".fm-scratch", ".DS_Store"}


def tree(folder, files):
    pre = folder + "/"
    out = {}
    for f in files:
        if f.startswith(pre) and not any(part in SKIP for part in f[len(pre):].split("/")):
            out[f[len(pre):]] = f
    return out


def digest(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


inp = read_input()
facts, a, b, files = inp["facts"], inp["inputs"]["a"], inp["inputs"]["b"], inp["files"]
A, B = tree(a, files), tree(b, files)
only_a = sorted(set(A) - set(B))
only_b = sorted(set(B) - set(A))
same, differ = 0, []
for rel in sorted(set(A) & set(B)):
    ha, hb = digest(A[rel]), digest(B[rel])
    if ha == hb:
        same += 1
    else:
        differ.append({"path": rel, "a_sha256": ha, "b_sha256": hb})
want = {
    "a": a, "b": b, "files_a": len(A), "files_b": len(B), "same": same,
    "only_a": only_a[:CAP], "only_b": only_b[:CAP], "differ": differ[:CAP],
    "omitted": {"only_a": max(0, len(only_a) - CAP), "only_b": max(0, len(only_b) - CAP),
                "differ": max(0, len(differ) - CAP)},
    "skipped_names": sorted(SKIP),
}
if not isinstance(facts, dict):
    fail("the report isn't an object")
bad = sorted(k for k in set(want) | set(facts) if facts.get(k) != want.get(k))
if bad:
    shown = {k: want.get(k) for k in bad}
    fail(f"the report differs from the folders in {', '.join(bad)}; the folders give {str(shown)[:400]}")
