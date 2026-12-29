"""Choose what fits in Smith's file list and search results. No file reads or model calls."""
from collections import Counter
import heapq
import re

# These tracked mirrors can contain many more paths than the application itself.
_MIRRORS = (".sampo/tasks/", ".sampo/archive/", ".sampo/research/")
_TASK = re.compile(r"\bt-\d+\b")
_NAME = re.compile(r"[\w./-]+")
_QUOTED = re.compile(r"""[`"']([^`"'\n]+)[`"']""")
_PART = re.compile(r"[^\W_]+")
_CASE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_COMMON = frozenset("the for and with from when this that into using fix use add change update tests test".split())
_ASSETS = (".png", ".jpg", ".jpeg", ".webp", ".woff", ".woff2", ".pdf", ".ico", ".gif")


def words(text):
    return {t.casefold() for t in _PART.findall(_CASE.sub(" ", text)) if len(t) > 2} - _COMMON


def path_key(request):
    """Prefer exact paths, named tasks, basenames, then filename and folder words. Ties keep Git order."""
    query = (request or "")[:16384]
    lower_query = query.casefold()
    named = {s.removeprefix("./").rstrip(".") for s in _NAME.findall(lower_query)} - _COMMON
    named.update(s.removeprefix("./") for s in _QUOTED.findall(lower_query))
    tasks = set(_TASK.findall(lower_query))
    terms = words(query)

    def key(path):
        lower = path.casefold()
        if lower in named:
            return (0, 0)
        folder, _, filename = path.rpartition("/")
        name = filename.casefold()
        if lower.startswith(_MIRRORS):
            if tasks and name.startswith("t-"):
                task = _TASK.match(name)
                if task and task[0] in tasks:
                    return (0, 1)
            return (0, 2) if name in named and "." in name else (2, 0)
        if name in named:
            return (0, 2)
        stem = filename.rsplit(".", 1)[0]
        score = 6 * (stem.casefold() in named) + 3 * len(terms & words(stem)) + len(terms & words(folder))
        return (1, -score, lower.endswith(_ASSETS), "/" in lower)

    return key


HISTORY_PATHS = 4096


def history_args(revision="HEAD"):
    return ("log", "--no-show-signature", "--first-parent", "-24", "--no-renames", "--name-only", "--format=",
            "--no-ext-diff", "--no-textconv", "-z", revision, "--")


def ordered(names, request, recent=()):
    """Keep named paths first. Give recent work two slots in three after that, if the tree exceeds 200 paths."""
    if not names or len(names) <= 20 or not request:
        return names
    rank = path_key(request)
    ranked = sorted(names, key=rank)
    if len(names) <= 200 or not recent:
        return ranked
    # Only promote tracked names. A removed file or a path from a different branch must never enter the list.
    tracked = set(names)
    counts = Counter(p for p in recent[:HISTORY_PATHS]
                     if p in tracked and not p.casefold().startswith(_MIRRORS) and not p.casefold().endswith(_ASSETS))
    if not counts:
        return ranked
    first = next((i for i, p in enumerate(ranked) if rank(p)[0] != 0), len(ranked))
    result = ranked[:first]
    seen = set(result)
    frequent = (p for p, _ in counts.most_common(60) if p not in seen)
    for p in ranked[first:]:
        if p in seen:
            continue
        result.append(p)
        seen.add(p)
        for _ in range(2):
            extra = next(frequent, None)
            if extra is None:
                result.extend(path for path in ranked if path not in seen)
                return result
            result.append(extra)
            seen.add(extra)
    return result


def search_hits(rows, request, limit=80):
    """One hit per file before a second from any. Keep small results in their original order.

    The caller has already removed hidden paths. Only keep the best 'limit' rows and one
    rank and line count per visible file, even when the pattern matches every line.
    """
    rank, files, total = path_key(request), {}, 0

    def candidates():
        nonlocal total
        for path, line in rows:
            if path not in files:
                files[path] = (rank(path), 0)
            key, count = files[path]
            files[path] = (key, count + 1)
            total += 1
            yield key[0] == 2, count, key, total, line

    best = heapq.nsmallest(limit, candidates())
    if total <= limit:
        best.sort(key=lambda item: item[3])
    return [item[-1] for item in best], total - len(best)
