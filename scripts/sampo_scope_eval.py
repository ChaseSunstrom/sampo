"""How much historical Sampo repair evidence is visible to a planner? Local Git and prompt assembly only."""
import collections
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
from types import SimpleNamespace

from sampo_quality import CASES, ROOT
sys.path.insert(0, str(ROOT / "plugin/lib"))
from sampo import models, serve  # noqa: E402


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(ROOT), *args],
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0"),
                                   timeout=15).decode("utf-8", "replace")


def packed(files):
    """The rejected candidate, retained only for controlled comparisons."""
    def block(rows):
        dirs = {}
        for path in rows:
            folder, sep, name = path.rpartition("/")
            dirs.setdefault(folder + sep, []).append(name)
        return json.dumps(dirs, ensure_ascii=False, separators=(",", ":"))

    leading = "\n".join(files[:24])
    if len(files) <= 24:
        return leading
    groups = [block(files[i:i+32]) for i in range(24, min(len(files), 120), 32)]
    if len(files) > 120:
        groups.append(block(files[120:]))
    return leading + ("\nAdditional files by directory (one JSON object per line). Join each directory key "
                      "to a filename in its list. Return full relative paths only.\n") + "\n".join(groups)


def candidates(case, group=serve._group_files):
    parent = git("rev-parse", case.revision + "^").strip()
    tracked = list(filter(None, git("ls-tree", "--name-only", "-r", "-z", parent).split("\0")))
    heads = [SimpleNamespace(title=case.request, sections=[])]
    plain = serve._plan_files(heads, tracked)
    recent = serve._recent_files(str(ROOT), parent)
    adaptive = serve._augment_candidates(heads, tracked, plain, recent)
    grouped = group(adaptive)
    wide = "\n".join(plain)
    return tracked, wide, grouped if len(grouped.encode()) < len(wide.encode()) else wide


def visible(listing):
    rows = listing.splitlines()
    # Include partial groups in the diagnostic count only when a complete JSON object survived.
    for index, item in enumerate(rows):
        if item.startswith("Additional files by directory"):
            if index + 1 == len(rows):
                return rows[:index], True
            groups = [json.loads(line) for line in rows[index+1:]]
            paths = rows[:index] + [folder+name for group in groups for folder, names in group.items() for name in names]
            assert len(paths) == len(set(paths))
            return paths, False
    return rows, False


def window(case, listing, context):
    prompt = f"Task T-0001: {case.request}\nBrief:\n{case.request}\nFiles:\n"
    messages = [dict(role="system", content=serve.DIRECT_PLAN_SYSTEM), dict(role="user", content=prompt + listing)]
    cap = serve._local_plan_context(dict(context=context), messages, True)
    final = messages[1]["content"]
    assert final.startswith(prompt)
    seen, dangling = visible(final[len(prompt):])
    return seen, dangling, cap, models.prompt_tokens(messages)


def replay(context=4096, group=serve._group_files):
    results = collections.defaultdict(list)
    for key, case in CASES.items():
        tracked, wide, adaptive = candidates(case, group)
        # Compare with the fix only after the ranking inputs have been fixed on its parent.
        source = set(git("diff", "--name-only", case.revision+"^", case.revision,
                         "--", "plugin/lib/sampo").splitlines())
        test = "plugin/tests/" + case.intended.split(".")[0] + ".py"
        assert source and source.issubset(tracked)
        for mode, listing in (("plain", wide), ("adaptive", adaptive)):
            paths, dangling, cap, estimated = window(case, listing, context)
            shown = set(paths)
            assert shown.issubset(tracked)
            results[mode].append(dict(case=key, files=len(shown), input_estimate=estimated, cap=cap, dangling=dangling,
                                      source=source.issubset(shown), test=test in shown, existed=test in tracked,
                                      both=source.issubset(shown) and test in shown))
    return results


def report(results):
    for mode, rows in results.items():
        counts = {k: sum(r[k] for r in rows) for k in ("source", "test", "both", "existed", "dangling")}
        medians = {k: statistics.median(r[k] for r in rows) for k in ("files", "input_estimate", "cap")}
        yield dict(mode=mode, cases=len(rows), counts=counts, medians=medians, min_output=min(r["cap"] for r in rows))


if __name__ == "__main__":
    print(json.dumps(list(report(replay())), sort_keys=True))
