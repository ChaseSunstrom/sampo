"""Two read-only Sampo inbox reviewers. Output suggests a file to inspect, never a task transition.

Preview lists only IDs and counts. Select exactly two IDs to pin their input before
running with --execute PIN. No runner, project API, completion credit or tools.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import threading
import time

from sampo_lanes import BUILD, _git, _read_env
from sampo_reconcile import _capture


def _read(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_size > limit or before.st_nlink != 1:
            raise ValueError("unexpected source")
        data = stream.read(limit + 1)
        after = path.lstat()
        if (len(data) != before.st_size or before.st_ctime_ns != after.st_ctime_ns
                or not os.path.samestat(before, after)):
            raise ValueError("changed source")
        return data


def _titles(project, selected):
    """Only fresh requests and local follow-ups in the Sampo inbox. Never send a body to a reader."""
    tasks = project / "tasks"
    if tasks.resolve(strict=True) != tasks:
        raise ValueError("indirect task store")
    inbox = _read(project / "INBOX.md", 4 << 20).decode()
    visible = Counter(re.findall(r"(?m)^- (T-[0-9]+) ", inbox))
    files = defaultdict(list)
    for path in tasks.glob("T-*-*.md"):
        key = "T-" + path.name.split("-", 2)[1]
        if visible[key] == 1 and (not selected or key in selected):
            files[key].append(path)
    for key in sorted(files):
        if len(files[key]) != 1:
            continue
        try:
            data = _read(files[key][0], 128 << 10)
            text = data.decode()
            if _capture(text, key, sources=("user", "discovered", "followup")) is None:
                continue
            title = text.partition("\n---\n")[2].split("\n", 1)[0][2:]
        except (OSError, ValueError, OverflowError):
            continue
        yield key, hashlib.sha256(data).hexdigest(), title


def _paths(raw):
    for line in raw.split(b"\0"):
        meta, _, value = line.partition(b"\t")
        if (meta.startswith((b"100644 blob ", b"100755 blob ")) and re.fullmatch(
                rb"plugin/(?:lib/sampo/(?:[a-zA-Z0-9_]+/)*|tests/test_)[a-zA-Z0-9_]+\.py", value)):
            yield value.decode("ascii")


def snapshot(selected):
    from sampo_reader_menu import proposal
    root = Path(__file__).resolve().parents[1]
    env = _read_env()

    def read(*args):
        return _git(root, env, *args)[1]

    common = Path(os.fsdecode(read("rev-parse", "--path-format=absolute", "--git-common-dir")).strip())
    project = common.parent / "state/projects/foreman-4a056f"
    head = read("rev-parse", "--verify", BUILD + "^{commit}").strip().decode("ascii")
    paths = tuple(_paths(read("ls-tree", "-rz", head, "--", "plugin/lib/sampo", "plugin/tests")))
    if common.name != ".git" or "plugin/lib/sampo/serve.py" not in paths or "plugin/tests/test_serve.py" not in paths:
        raise ValueError("unexpected project")
    rows = {}
    for key, digest, title in _titles(project, selected):
        item = proposal(title, paths)
        if item:
            if (len(item["question"]) > 2400 or not 2 <= len(item["choices"]) <= 8
                    or not set(item["anchors"]) <= set(item["choices"]) <= set(paths)):
                raise ValueError("bad menu")
            rows[key] = {"digest": digest, **item}
    if selected and rows.keys() != set(selected):
        raise ValueError("ineligible selection")
    if read("rev-parse", "--verify", BUILD + "^{commit}").strip().decode("ascii") != head:
        raise ValueError("moving integration")
    return head, rows


def _pin(head, rows):
    payload = json.dumps([head, rows], separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def review(selected, pin=None):
    if (selected or pin is not None) and (len(selected) != 2 or len(set(selected)) != 2
                                        or any(not re.fullmatch(r"T-[0-9]{1,9}", t) for t in selected)):
        raise ValueError("select two different tasks")
    head, rows = snapshot(selected)
    stamp = _pin(head, rows)
    if pin is None:
        return dict(head=head, pin=stamp if selected else None,
                    candidates={k: [len(r["choices"]), len(r["anchors"])] for k, r in rows.items()})
    if pin != stamp:
        raise ValueError("stale selection")
    from sampo_reader_route import Route
    route = Route(enabled=True)
    route.admit()
    ready = threading.Barrier(2, timeout=5)
    if snapshot(selected) != (head, rows):
        raise ValueError("moved before dispatch")

    def choose(key):
        menu = rows[key]
        choices = menu["choices"]
        ready.wait()
        start = time.monotonic()
        result = route.choose(menu["question"], len(choices))
        end = time.monotonic()
        index = result["pick"]
        if type(index) is not int or not 0 <= index <= len(choices):
            raise ValueError("out of range")
        path = choices[index - 1] if index else None
        return start, end, dict(task=key, inspect=path, anchor_match=path in menu["anchors"],
                                prompt=result["prompt"], output=result["output"], seconds=result["seconds"])

    with ThreadPoolExecutor(max_workers=2) as pool:
        calls = list(pool.map(choose, sorted(rows)))
    if snapshot(selected) != (head, rows):
        raise ValueError("moved during review")
    return dict(head=head, pin=stamp, purpose="advice only", suggestions=[r for _, _, r in calls],
                overlap_s=round(max(0, min(e for _, e, _ in calls) - max(s for s, _, _ in calls)), 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--execute", metavar="PIN", help="run the two local readers once on this exact selection")
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    try:
        result = review(args.ids, args.execute)
    except (LookupError, OSError, TypeError, RuntimeError, ValueError, subprocess.SubprocessError):
        parser.error("review refused or incomplete, discard the pair and inspect local inputs and capacity")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
