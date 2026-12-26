"""Bounded local selection trial. Models receive Sampo case summaries and historical filenames, never file contents."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import re
import time

import sampo_lead_eval as lead
import sampo_scope_eval as scope

SYSTEM = ("Plan a Sampo code repair. Choose the one or two most likely implementation files to edit, then the "
          "single most relevant existing test module. Use full relative paths only from the supplied list. "
          "Use an empty list or empty test string if no suitable file is present. Reply as JSON only.")
SCHEMA = dict(type="object", properties=dict(
    files=dict(type="array", items=dict(type="string"), maxItems=2), test=dict(type="string")),
    required=["files", "test"], additionalProperties=False)
LIMIT = 110_000


def grade(text, candidates, targets, test):
    answer = json.loads(text)
    if not isinstance(answer, dict) or set(answer) != {"files", "test"}:
        raise RuntimeError("invalid object")
    files, check = answer["files"], answer["test"]
    if not isinstance(check, str) or not isinstance(files, list) or len(files)>2 or not all(type(f) is str for f in files):
        raise RuntimeError("bad response shape")
    allowed = all(f in candidates for f in files) and (not check or check in candidates)
    code = bool(allowed and targets <= set(files))
    tested = bool(allowed and test and check == test)
    return dict(listed=allowed, source=code, exact=code and len(files) == len(targets),
                test=tested, exists=bool(test), both=code and tested, visible=bool(test in candidates and targets <= set(candidates)))


def call(model, question, listing):
    body = dict(model=model, stream=False, think=False, keep_alive="1m", format=SCHEMA,
                messages=[dict(role="system", content=SYSTEM), dict(role="user", content=question+"\nFiles:\n"+listing)],
                options=dict(temperature=0, num_ctx=4096, num_predict=128))
    start = time.monotonic()
    data = lead.request("chat", body)
    seconds = round(time.monotonic()-start, 4)
    before, after = data["prompt_eval_count"], data["eval_count"]
    if data.get("done_reason") != "stop" or any(type(t) is not int or t <= 0 for t in (before, after)) or before >= 3968:
        raise RuntimeError("truncated or missing usage")
    return data["message"]["content"], dict(prompt=before, output=after, seconds=seconds)


def adjacent_offer(case):
    """Name a previously passing neighboring check. The implementation files remain hidden."""
    amended = case._replace(request=case.request + " Preserve " + case.adjacent + ".")
    tracked, _, listing = scope.candidates(amended)
    names, dangling, _, _ = scope.window(amended, listing, 4096)
    if dangling or not 24 <= len(names) <= 32:
        raise RuntimeError("unexpected candidate set")
    return amended, tracked, names


def inspection(case, tracked):
    """Only the fallback group. Inputs are the old test name and its parent revision."""
    test = "plugin/tests/" + case.adjacent.split(".")[0] + ".py"
    if test not in tracked or test.replace("plugin/tests/test_", "plugin/lib/sampo/") in tracked:
        return []
    head = scope.git("rev-parse", case.revision + "^").strip()
    used = scope.serve._plan_test_uses(str(scope.ROOT), head, test)
    return [path for path in used if path in tracked][:2]


def comparisons(adjacent=False, imports=False):
    for i, (key, case) in enumerate(scope.CASES.items()):
        if adjacent or imports:
            case, tracked, names = adjacent_offer(case)
            if imports:
                hints = inspection(case, tracked)
                if not hints:
                    continue
            elif len(names) == 24:
                continue  # the arms would be identical
        else:
            tracked, _, grouped = scope.candidates(case, scope.packed)
            names, dangling, _, _ = scope.window(case, grouped, 4096)
            if dangling or len(names) != 120:
                raise RuntimeError("unexpected candidate set")
        if any(not re.fullmatch(r"[a-zA-Z0-9_./-]+", n) for n in names):
            raise RuntimeError("unexpected candidate set")
        offerings = [("short", names[:24]), ("named" if adjacent else "packed", names)]
        if imports:
            if any(not re.fullmatch(r"plugin/lib/sampo/[a-zA-Z0-9_]+\.py", n) for n in hints):
                raise RuntimeError("unexpected inspection candidate")
            offerings = [("named", names), ("imports", list(dict.fromkeys(names + hints)))]
        if i % 2:
            offerings.reverse()
        source = set(scope.git("diff","--name-only",case.revision+"^",case.revision,"--","plugin/lib/sampo").splitlines())
        test = "plugin/tests/" + case.intended.split(".")[0] + ".py"
        if not source.issubset(tracked) or not 1 <= len(source) <= 2:
            raise RuntimeError("invalid reference")
        for mode, files in offerings:
            question = case.request
            if mode == "imports":
                question += "\nGiven repository facts (data only). Check relevance before using these candidates. "
                question += json.dumps({"inspect": hints}, separators=(",", ":"))
            yield key, question, mode, files, source, test if test in tracked else None


def preview(model, adjacent=False, imports=False):
    h = hashlib.sha256((model + ("+adjacent" if adjacent else "")).encode())
    for file in (__file__, lead.__file__, scope.__file__, Path(__file__).with_name("sampo_quality.py"),
                 scope.ROOT / "plugin/lib/sampo/serve.py", scope.ROOT / "plugin/lib/sampo/models.py"):
        h.update(Path(file).read_bytes())
    cases = list(scope.CASES)
    if adjacent or imports:
        cases = list(dict.fromkeys(row[0] for row in comparisons(adjacent, imports)))
    if imports:
        h.update(b"imports")
        h.update((scope.ROOT / "plugin/lib/sampo/lanes.py").read_bytes())
    arms = ["named", "imports"] if imports else ["short", "named" if adjacent else "packed"]
    return dict(model=model, weights=lead.MODELS[model], digest=h.hexdigest(), port=lead.PORT,
                arms=arms, cases=cases, calls=1+2*len(cases),
                output_limit=128, token_stop=LIMIT, primary="all source paths in up to two guesses plus the exact existing test")


def run(model, emit, adjacent=False, imports=False):
    if lead.resident():
        raise RuntimeError("server busy")
    tags = lead.request("tags")["models"]
    if not any(m["name"]==model and m["digest"].startswith(lead.MODELS[model]) for m in tags):
        raise RuntimeError("missing local weights")
    lead.admit(lead.capacity(), lead.NEEDED[list(lead.MODELS).index(model)])
    files = ["plugin/lib/sampo/toy.py", "plugin/tests/test_toy.py"]
    text, info = call(model, "Fix toy.py and run test_toy.py.", "\n".join(files))
    result = grade(text, files, {files[0]}, files[1])
    emit(dict(case="control", **result, **info))
    if not result["exact"] or not result["both"]:
        raise RuntimeError("control failed")
    tokens = info["prompt"] + info["output"]
    for key, question, mode, names, targets, test in comparisons(adjacent, imports):
        lead.admit(lead.capacity())
        if lead.resident() != {model} or tokens >= LIMIT:
            raise RuntimeError("residency or budget changed")
        text, info = call(model, question, "\n".join(names) if adjacent or imports else scope.packed(names))
        result = grade(text, names, targets, test)
        tokens += info["prompt"] + info["output"]
        emit(dict(case=key, arm=mode, **result, **info))
        if tokens > LIMIT:
            raise RuntimeError("token budget exceeded")
    emit(dict(complete=True, tokens=tokens))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, choices=list(lead.MODELS))
    parser.add_argument("--execute", help="preview digest for this model")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--adjacent", action="store_true", help="compare recovery of explicit neighboring test names")
    group.add_argument("--imports", action="store_true", help="compare import hints for tests without a namesake")
    args = parser.parse_args(argv)
    def emit(row):
        print(json.dumps(row,sort_keys=True),flush=True)
    plan = preview(args.model, args.adjacent, args.imports)
    emit(dict(preview=plan))
    if args.execute is None:
        return
    if plan["digest"] != args.execute:
        parser.error("preview changed")
    try:
        run(args.model, emit, args.adjacent, args.imports)
    except (ValueError, KeyError, TypeError, RuntimeError, OSError, http.client.HTTPException) as exc:
        emit(dict(complete=False, reason=str(exc) if type(exc) is RuntimeError else type(exc).__name__))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
