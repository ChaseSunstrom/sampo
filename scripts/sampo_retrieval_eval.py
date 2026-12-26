"""Offline evaluation of Sampo repair file selection. Report scores only. Read Git objects without checking them out."""
import json
import os
from pathlib import Path
import re
import subprocess
import zlib

import sampo_scope_trial as selection
from sampo import retrieval

SYMBOL = re.compile(r"^[ \t]*(?:async +)?(?:def|class)\s+([A-Za-z_]\w*)", re.M)


def terms(text):
    return re.findall("[a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower())


def documents(names, sources):
    """Give each file a name and at most 128 distinct words from previous declarations."""
    docs = []
    for name, source in zip(names, sources, strict=True):
        title = " ".join(terms(Path(name).stem))
        symbols = SYMBOL.findall(source.decode("utf-8", "replace")) if name.endswith(".py") else []
        words = list(dict.fromkeys(terms(" ".join(symbols))))[:128]
        docs.append((name, title + "\n" + " ".join(words)))
    return docs


def parent_files(revision, names):
    """Only read the tracked candidate names chosen by the historical scope trial on the repair's parent."""
    if not re.fullmatch(r"[a-f0-9]{40}", revision) or not all(re.fullmatch(r"[a-zA-Z0-9_./-]+", n) for n in names):
        raise ValueError("invalid historical file list")
    with subprocess.Popen(["git", "--no-replace-objects", "-C", str(selection.scope.ROOT), "cat-file", "--batch"],
                          env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0"),
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as reader:
        for name in names:
            reader.stdin.write(f"{revision}^:{name}\n".encode())
            reader.stdin.flush()
            header = reader.stdout.readline().split()
            if len(header) != 3 or header[1] != b"blob":
                raise ValueError("missing parent blob")
            body = reader.stdout.read(int(header[2]))
            if reader.stdout.read(1) != b"\n":
                raise ValueError("short parent blob")
            yield body
        reader.stdin.close()
        if reader.wait(timeout=10):
            raise RuntimeError("could not read parent")


def history():
    for key, question, mode, names, source, _ in selection.comparisons():
        if mode == "packed":
            parent = parent_files(selection.scope.CASES[key].revision, names)
            yield dict(site="scope", query=question, docs=documents(names, parent), used=sorted(source))


def vectors(texts):
    """CPU comparison using hashed within-word trigrams. No trained model."""
    out = []
    for text in texts:
        counts = [0] * 512
        for word in terms(text):
            for i in range(len(word) - 2):
                counts[zlib.crc32(word[i:i+3].encode()) % len(counts)] += 1
        out.append(counts)
    return out


def overlap(query, texts):
    wanted = set(terms(query))
    return [len(wanted.intersection(terms(t))) + len(wanted.intersection(terms(t.splitlines()[0]))) for t in texts]


def evaluate(cases, k):
    embed = retrieval.Embedder("trigrams", vectors, loopback=True)
    rank = retrieval.Reranker(overlap, loopback=True)
    report = retrieval.replay(cases, embedders=[embed], reranker=rank, k=k)
    if report["cases"] != len(cases) or not cases:
        raise RuntimeError("incomplete replay")
    del report["sites"]
    report["available"] = sum(bool(set(r["used"]).intersection(dict(r["docs"]))) for r in cases)
    scores = [retrieval._score(dict(r["docs"]), set(r["used"]), k) for r in cases]
    base = dict(hit=sum(h for h, _ in scores) / len(cases), mrr=sum(rr for _, rr in scores) / len(cases), cases=len(cases))
    arms = report["arms"] = {"current": base, **report["arms"]}
    report["winner"] = max(arms, key=lambda name: (arms[name]["mrr"], arms[name]["hit"]))
    return report


def comparison(cases, k):
    implementation = [dict(r, docs=[d for d in r["docs"] if d[0].startswith("plugin/lib/sampo/")]) for r in cases]
    return {"mixed": evaluate(cases, k), "implementation": evaluate(implementation, k)}


if __name__ == "__main__":
    print(json.dumps(comparison(list(history()), 5), indent=2, sort_keys=True))
