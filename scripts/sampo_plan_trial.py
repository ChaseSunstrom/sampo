"""Compare full and scope-only planning on existing Sampo contracts. No filesystem writes or tool use by models."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import re
import time

import sampo_lead_eval as lead
import sampo_scope_trial as trial

scope = trial.scope
serve = scope.serve
NARROW = ('Plan file selection only. The task already has its acceptance criteria. You have no tools. '
          'Return only {"scope":["path"]} with the exact existing paths most likely to change, including the '
          'relevant regression test and implementation. Use the fewest necessary files, up to six, from Files.')
FOCUSED = ('Only select files. The task already has a plan and acceptance criteria. No tools. '
           'Return only {"scope":["implementation","test"]} with exact existing paths from Files. '
           'Use the named test module and the single most relevant implementation from inspect. '
           'Check which implementation owns the change. A test helper or common dependency is rarely the target. '
           'Add another path only when the task explicitly requires editing it. No directories, maximum six paths.')
LIMIT = 60000
MAX_REPLY = 1024


LEGACY = ("Plan one change from the task brief and ranked file paths. You have no tools. "
                      "Return only one JSON object matching this schema: " + serve.PLAN_WORKER_SCHEMA)
EXAMPLE = serve.DIRECT_PLAN_SYSTEM


OWNERS = ('Select implementation files to edit. The named test is already included. '
          'The inspect list gives likely owners in descending order from references in the named test. '
          'Prefer its first entry unless another module owns the behavior. Ignore common dependencies. '
          'Choose one file for a single change. Add another only if the task requires a second implementation. '
          'Return only a JSON object with edit containing the selected file numbers, for example {"edit":[3]}. '
          'If no owner is listed return {"edit":[]}. No tools.')


def owner_menu(prompt, names):
    """Resolve one named test from shown files. No expected answer or reference commit is available."""
    before, mark, listing = prompt.rpartition("\nFiles:\n")
    if not mark or listing.splitlines() != names or len(names) != len(set(names)):
        return None
    words = set(re.findall(r"\btest_\w+\b", before))
    tests = [f for f in names if f.startswith("plugin/tests/") and f.endswith(".py") and Path(f).stem in words]
    paths = [f for f in names if re.fullmatch(r"plugin/lib/sampo/[A-Za-z0-9_]+\.py", f)]
    if len(tests) != 1 or not paths:
        return None
    menu = "\n".join(f"{i} {name}" for i, name in enumerate(paths, 1))
    return before + f"\nIncluded test: {tests[0]}\nFiles:\n" + menu, paths, tests[0]


def owner_scope(text, paths, test):
    try:
        value = json.loads(text)
    except (ValueError, RecursionError):
        return ""
    if not isinstance(value, dict) or set(value) != {"edit"}:
        return ""
    ids = value["edit"]
    if (not isinstance(ids, list) or not 1 <= len(ids) <= 5 or
            not all(type(i) is int and 1 <= i <= len(paths) for i in ids) or len(set(ids)) != len(ids)):
        return ""
    return json.dumps({"scope": [paths[i-1] for i in ids] + [test]})


def contract_grade(text, names, sources, test):
    """Only in-memory structure, never a model-proposed command or a file lookup from a reply."""
    from sampo import core as c, cli
    result = grade(text, names, sources, test)
    doc = serve._plan_doc(text)
    scope = doc.get("scope")
    raw = [x.strip() for x in scope if isinstance(x, str)] if isinstance(scope, list) else []
    kept = [f for f in raw if f in names][:6]
    result.update(parsed=bool(doc), has_scope=isinstance(scope, list), unlisted=sum(f not in names for f in raw),
                  filtered=(sources | {test}) <= set(kept), content=False, joint=False)
    if not doc:
        return result
    try:
        serve._check_direct_plan(text)
    except RuntimeError:
        return result  # the worker rejects copied placeholders before applying any of the reply
    doc.update(serve._plan_shapes(doc))
    crit, steps = doc.get("criteria"), doc.get("steps")
    if not (isinstance(crit, list) and crit and isinstance(steps, list) and steps
            and all(isinstance(s, str) and s.strip() for s in steps + crit)
            and all(isinstance(doc.get(k), str) and doc[k].strip() for k in ("interpretation", "approach", "risks"))
            and all(all(c.split_verify(x)) for x in crit) and not c.change_coverage_gap("M", steps, crit)):
        return result
    b = c.Brief({"id": "T-0001", "type": "FIX", "tier": "M", "status": "captured", "scope": kept}, [], "", [])
    b.detached = True
    doc.update(serve._plan_functions(b, doc))
    if not isinstance(doc.get("functions"), list) or not all(isinstance(v, str) for v in doc["functions"]):
        return result
    try:
        cli._plan_into(b, doc, crit, steps)
    except c.PolicyError:
        return result
    gaps = c._content_gaps(b, "normal")
    result["content"] = not any(c.gap_field(g) in ("interpretation", "approach") for g in gaps)
    result["joint"] = result["content"] and result["both"]
    return result


def cases():
    for key, question, mode, names, source, test in trial.comparisons(imports=True):
        if mode != "imports" or not test:
            continue
        request, evidence = question.split("\n", 1)
        example = scope.CASES[key].adjacent
        brief = json.dumps({"Acceptance criteria": "- [ ] " + request + " Preserve " + example},
                           separators=(",", ":"))
        prompt = f"Task T-0001: {request}\nBrief:\n{brief}\n{evidence}\nFiles:\n" + "\n".join(names)
        yield key, prompt, names, source, test


def import_baseline(rows):
    """Zero-inference baseline. Read the named check on the parent, never the repaired source."""
    for key, prompt, names, sources, test in rows:
        menu = owner_menu(prompt, names)
        if not menu:
            raise RuntimeError("no unambiguous named test")
        _, paths, named = menu
        head = scope.git("rev-parse", scope.CASES[key].revision + "^").strip()
        method = serve._named_test_method(prompt, named)
        for arm, focus in (("module", None), ("method", method)):
            matches = serve._plan_test_uses(str(scope.ROOT), head, named, focus)
            choice = next((path for path in matches if path in paths), None)
            text = json.dumps({"scope": [choice, named] if choice else []})
            yield dict(case=key, arm=arm, **grade(text, names, sources, test))


def import_history():
    """Replay a named test on its parent commit. Publish counts only. No inference or checkout."""
    from sampo import lanes
    log = scope.git("log", "--pretty=format:@%H", "--no-merges", "--since=2026-11-25T00:00:00Z",
                    "--name-only", "1d14bdcfe8", "--", "plugin/lib/sampo", "plugin/tests")
    groups = {kind: dict(sampled=0, new_file=0, cases=0, hints=0, first=0, first_two=0)
              for kind in ("nested", "flat")}
    for row in log.split("@")[1:]:
        rev, *paths = row.splitlines()
        sources = [x for x in paths if re.fullmatch(r"plugin/lib/sampo/(?:\w+/)*\w+\.py", x)]
        tests = [x for x in paths if re.fullmatch(r"plugin/tests/test_\w+\.py", x)]
        if len(sources) != 1 or len(tests) != 1 or not re.fullmatch(r"[0-9a-f]{40}", rev):
            continue
        group = groups["nested" if sources[0].count("/") > 3 else "flat"]
        if group["sampled"] >= 120:
            continue
        group["sampled"] += 1
        head, test = rev + "^", tests[0]
        files = set(scope.git("ls-tree", "-r", "--name-only", head, "--", "plugin/lib/sampo", test).splitlines())
        if test not in files or sources[0] not in files:
            group["new_file"] += 1
            continue
        nearby = "plugin/lib/sampo/" + test[len("plugin/tests/test_"):]
        ranked = [nearby] if nearby in files else serve._plan_test_uses(str(scope.ROOT), head, test)
        hints = [f for f in ranked if f in files and not lanes.is_credential(str(scope.ROOT / f))][:2]
        group["cases"] += 1
        group["hints"] += bool(hints)
        group["first"] += hints[:1] == sources
        group["first_two"] += sources[0] in hints
    return groups


def grade(text, names, sources, test):
    proposed = serve._plan_doc(text).get("scope")
    valid = (isinstance(proposed, list) and 1 <= len(proposed) <= 6 and
             all(isinstance(f, str) and f.strip() in names for f in proposed))
    paths = {f.strip() for f in proposed} if valid else set()
    target = sources | {test}
    return dict(valid=valid, source=sources <= paths, test=test in paths, both=target <= paths,
                exact=paths == target, extra=len(paths-target), visible=target <= set(names))


def file_schema(names):
    """Only candidates from the actual listing. No reference implementation or answer key."""
    return dict(type="object", properties={"scope": dict(type="array", minItems=1, maxItems=6,
                items=dict(type="string", enum=list(dict.fromkeys(names))))},
                required=["scope"], additionalProperties=False)


def preview(model, rows, contract=False, *, focused=False, constrained=False, owners=False):
    if sum((contract, focused, constrained, owners)) > 1:
        raise ValueError("choose one experiment")
    arm = "owners" if owners else "constrained" if constrained else "focused" if focused else "example" if contract else "scope"
    h = hashlib.sha256((model + "+" + arm).encode())
    for file in (__file__, lead.__file__, trial.__file__, scope.__file__, serve.__file__):
        h.update(Path(file).read_bytes())
    if contract or focused or constrained or owners:
        from sampo import core, cli
        for path in (core.__file__, cli.__file__):
            h.update(Path(path).read_bytes())
    for key, prompt, names, sources, test in rows:
        h.update(json.dumps([key, prompt, names, sorted(sources), test]).encode())
    return dict(model=model, weights=lead.MODELS[model], digest=h.hexdigest(), port=lead.PORT,
                arm=arm,
                cases=[r[0] for r in rows], calls=1+2*len(rows), token_stop=LIMIT, max_reply=MAX_REPLY,
                primary="joint structure and strict file selection" if contract else
                        "all implementation files and the existing regression module within six listed paths",
                adoption=("at least one additional structured plan, no fewer joint or filtered hits per model, "
                          "no change to gate rules" if contract else
                          "retain every joint hit per model, no more extra files and fewer tokens per hit"))


def run(model, rows, emit, contract=False, *, focused=False, constrained=False, owners=False):
    if lead.resident():
        raise RuntimeError("model server already in use")
    if not any(r["name"] == model and r["digest"].startswith(lead.MODELS[model]) for r in lead.request("tags")["models"]):
        raise RuntimeError("missing local weights")
    used = 0

    def ask(row, arm, system):
        nonlocal used
        key, prompt, names, sources, test = row
        if arm == "owners":
            menu = owner_menu(prompt, names)
            if not menu:
                raise RuntimeError("no unambiguous named test")
            prompt, paths, chosen = menu
        stats = lead.capacity()
        lead.admit(stats, 0 if used else lead.NEEDED[list(lead.MODELS).index(model)])
        if lead.resident() != ({model} if used else set()) or used+4096 > LIMIT:
            raise RuntimeError("server residency or budget changed")
        messages = [dict(role="system", content=system), dict(role="user", content=prompt)]
        if serve._local_plan_context({"context": 4096}, messages, True) < MAX_REPLY or messages[-1]["content"] != prompt:
            raise RuntimeError("insufficient space")
        request = dict(model=model, stream=False, think=False, keep_alive="45s", messages=messages,
                       options=dict(temperature=0, num_ctx=4096, num_predict=MAX_REPLY))
        if constrained and arm != "example":
            request["format"] = file_schema(names)
        started = time.monotonic()
        data = lead.request("chat", request)
        elapsed = round(time.monotonic()-started, 4)
        before, after = data.get("prompt_eval_count"), data.get("eval_count")
        if any(type(v) is not int or v <= 0 for v in (before, after)):
            raise RuntimeError("missing usage")
        used += before+after
        ok = data.get("done_reason") == "stop" and before <= 4096-MAX_REPLY
        assess = contract_grade if (contract and arm != "control") or ((focused or constrained or owners) and arm == "example") else grade
        text = data["message"]["content"] if ok else ""
        result = assess(owner_scope(text, paths, chosen) if arm == "owners" else text, names, sources, test)
        emit(dict(case=key, arm=arm, prompt=before, output=after, seconds=elapsed, complete=ok,
                  free_gpu=stats["gpu"], free_ram=stats["ram"], **result))
        if lead.resident() != {model} or used > LIMIT:
            raise RuntimeError("server residency or budget changed")
        return result

    toy = ["plugin/lib/sampo/toy.py", "plugin/tests/test_toy.py"]
    control = ("control", "Edit both toy.py and its existing test.\nFiles:\n"+"\n".join(toy), toy, {toy[0]}, toy[1])
    if not ask(control, "control", NARROW)["exact"]:
        raise RuntimeError("control failed")
    for i, row in enumerate(rows):
        arms = [("full", LEGACY), ("example", EXAMPLE) if contract else ("scope", NARROW)]
        if focused or constrained:
            arms = [("example", EXAMPLE), ("constrained" if constrained else "focused", FOCUSED)]
        if owners:
            arms = [("example", EXAMPLE), ("owners", OWNERS)]
        for arm, system in arms[::-1] if i % 2 else arms:
            ask(row, arm, system)
    emit(dict(complete=True, tokens=used))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--model", choices=lead.MODELS)
    source.add_argument("--imports-only", action="store_true", help="evaluate import ranking without any model calls")
    source.add_argument("--import-history", action="store_true", help="score test hints on historical parent trees")
    parser.add_argument("--execute", help="digest from preview")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--contract", action="store_true", help="compare two complete plan formats")
    mode.add_argument("--focused", action="store_true", help="compare the current worker and a short file selector")
    mode.add_argument("--constrained", action="store_true", help="restrict the selector to listed paths")
    mode.add_argument("--owners", action="store_true", help="resolve a named test and select implementation numbers")
    args = parser.parse_args(argv)
    if args.import_history:
        if any((args.contract, args.focused, args.constrained, args.owners, args.execute is not None)):
            parser.error("the history comparison takes no model arguments")
        print(json.dumps(import_history(), sort_keys=True))
        return
    rows = list(cases())
    if not rows or len(rows) > 15:
        parser.error("unexpected case count")
    if args.imports_only:
        if any((args.contract, args.focused, args.constrained, args.owners, args.execute is not None)):
            parser.error("the import comparison takes no model arguments")
        for row in import_baseline(rows):
            print(json.dumps(row, sort_keys=True))
        return
    plan = preview(args.model, rows, args.contract, focused=args.focused, constrained=args.constrained, owners=args.owners)

    def emit(row):
        print(json.dumps(row, sort_keys=True), flush=True)

    emit(dict(preview=plan))
    if args.execute is None:
        return
    if args.execute != plan["digest"]:
        parser.error("preview changed")
    try:
        run(args.model, rows, emit, args.contract, focused=args.focused, constrained=args.constrained, owners=args.owners)
    except (KeyError, ValueError, TypeError, RuntimeError, OSError, http.client.HTTPException) as e:
        emit(dict(complete=False, reason=str(e) if type(e) is RuntimeError else type(e).__name__))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
