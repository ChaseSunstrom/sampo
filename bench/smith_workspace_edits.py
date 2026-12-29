"""Paired workspace development trial with numbered edits. Only --run --isolated-inference contacts Ollama."""
import argparse
from collections import Counter
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import signal

import smith_workspace_paired as paired
from smith_results import read, require
from smith_transfer_run import save

host, digest = paired.host, paired.digest
PLAN = Path(__file__).with_name("smith_workspace_edits_plan.json")
MODEL = dict(model="qwen3.5:9b", local_id="56671c2ab938", context=32768, think=False, seed=42)
CODE = """Implement the complete request in both modules. Keep existing behavior. Use only the standard library.
Respond as a JSON object keyed by the exact two paths. Each value is an array of non-overlapping edits.
Each edit has integer first, integer last and string source. Replace lines first through last inclusive with
source. For insertion BEFORE a line set first to its number and last to 0. Use an empty string for deletion.
Line numbers refer to the current listing, before any edits. Never include line numbers or diff markers in source.
Use real indentation and JSON newline escapes. Provide complete code for every changed region. Prefer small edits,
for example inserting a new function before an existing definition. Include public exports in the declaration
itself, before any freeze. Keep modules independently loadable where required. Follow the contract exactly.
Check boundary cases and wiring to existing callers. Do not edit tests or include explanations."""


def settings():
    return dict(parent=digest(paired.settings()), controller=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                model=MODEL, temperatures=list(paired.tools.TEMPERATURES))


def prepare(folder, public):
    require(settings() == read(PLAN), "freeze the numbered edit settings first")
    paired.prepare(folder, public)
    save(folder / "edits.json", settings())


def load(folder):
    require(settings() == read(PLAN) == read(folder / "edits.json"), "numbered edit protocol mismatch")
    return paired.load(folder)


def listing(prompt, paths):
    """Consume only the worker's current windows. Count lines so source text cannot impersonate another header."""
    intro, marker, text = prompt.partition("\nCurrent files\n")
    require(marker, "missing listing")
    visible = {path: [] for path in paths}
    numbered = []
    while text.startswith("=== "):
        header, _, text = text.partition("\n")
        match = re.fullmatch(r"=== (\S+) lines (\d+)-(\d+)", header)
        require(match and match[1] in visible, "invalid source header")
        path, first, last = match[1], int(match[2]), int(match[3])
        spans = visible[path]
        require(0 < first <= last and (not spans or spans[-1][0] + len(spans[-1][1]) <= first), "invalid range")
        chunks = text.split("\n", last - first + 1)
        require(len(chunks) == last - first + 2, "short listing")
        lines, text = chunks[:-1], chunks[-1].removeprefix("\n")
        spans.append((first, lines))
        numbered.append(header)
        numbered.extend(f"{n}|{line}" for n, line in enumerate(lines, first))
    require(all(visible.values()), "missing source")
    # The worker offers a second read and includes its file index until the first successful edit.
    initial = not intro.endswith("\n\nNo further READ calls. Return a patch.")
    intro = re.split(r"\n\n(?:\d+ additional UTF-8 bytes available\.|No further READ calls\.)", intro, maxsplit=1)[0]
    feedback = text.partition("\nLast attempt:\n")[0]
    return visible, initial, intro + "\n\nCurrent files\n" + "\n".join(numbered), feedback


def schema(paths, initial):
    def obj(fields):
        return dict(type="object", properties=fields, additionalProperties=False, required=list(fields))

    edit = obj(dict(first=dict(type="integer"), last=dict(type="integer"), source=dict(type="string")))
    return obj({p: dict(type="array", items=edit, minItems=int(initial)) for p in paths})


def unique(items):
    value = dict(items)
    require(len(value) == len(items), "repeated JSON key")
    return value


def source_lines(source):
    require(isinstance(source, str) and "\0" not in source, "expected text")
    source.encode("utf-8")
    lines = source.splitlines()
    require(lines == (source.removesuffix("\n").split("\n") if source else []), "use LF source")
    return lines


def translate(content, visible, initial):
    """Apply the complete proposal in memory. Supply the original worker with exact visible context."""
    edits = json.loads(content, object_pairs_hook=unique)
    require(isinstance(edits, dict) and edits.keys() == visible.keys(), "use both exact paths and no others")
    patch = ["*** Begin Patch"]
    for path, spans in visible.items():
        changes = edits[path]
        require(isinstance(changes, list), f"{path} needs an array of edits")
        regions = [[] for _ in spans]
        for item in changes:
            require(isinstance(item, dict) and item.keys() == {"first", "last", "source"}, "bad edit fields")
            a, b, source = item["first"], item["last"], item["source"]
            require(type(a) is type(b) is int and 0 < a and (b == 0 or b >= a), f"{path} invalid line numbers")
            replacement = source_lines(source)
            for (start, lines), region in zip(spans, regions):
                if start <= a < start + len(lines) and b < start + len(lines):
                    region.append((a - start, b - start + 1 if b else a - start, replacement))
                    break
            else:
                raise ValueError(f"{path} lines {a}-{b} outside a single displayed range")
        blocks = []
        for (_, lines), region in zip(spans, regions):
            updated, cursor = [], 0
            for a, b, replacement in sorted(region, key=lambda edit: edit[:2]):
                require(a >= cursor, f"{path} overlapping edits")
                updated.extend(lines[cursor:a])
                updated.extend(replacement)
                cursor = b
            updated.extend(lines[cursor:])
            if updated != lines:
                blocks.extend(["@@", *("-" + s for s in lines), *("+" + s for s in updated)])
        require(blocks or not initial, f"{path} must change in the first patch")
        if blocks:
            patch.append("*** Update File: " + path)
            patch.extend(blocks)
    require(len(patch) > 1, "no change")
    return "\n".join([*patch, "*** End Patch"])


def query(body, seconds):
    def expire(*_):
        raise TimeoutError("case deadline")

    require(host.tasks.local_id(body["model"]) == MODEL["local_id"], "wrong installed model")
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=seconds)
    previous = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        conn.request("POST", "/api/chat", json.dumps(body), {"Content-Type": "application/json"})
        response = conn.getresponse()
        require(response.status == 200, f"local model HTTP {response.status}")
        data = json.loads(response.read(2**20))
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        conn.close()
    require(data["model"] == body["model"] and data["done"], "unexpected model response")
    return dict(reply=data["message"]["content"], reason=data["done_reason"],
                input_tokens=data["prompt_eval_count"], output_tokens=data["eval_count"])


class Transport:
    def __init__(self, case, send):
        self.selection = paired.selection(case)
        self.paths = list(host.worker.selections(case["base"], json.loads(self.selection["reply"]))[0])
        self.send = send
        self.counts = Counter()
        self.turns = Counter()
        self.feedback = ""
        self.last_check = ""

    def __call__(self, request, seconds):
        kind = request["kind"]
        if kind == "select":
            return self.selection
        tests = kind == "tests"
        phase = "tests" if tests else "code"
        turn = self.turns[phase]
        self.turns[phase] += 1
        options = dict(num_ctx=MODEL["context"], num_predict=host.OUTPUT[kind], seed=MODEL["seed"] + turn,
                       temperature=paired.tools.TEMPERATURES[turn])
        body = dict(model=MODEL["model"], stream=False, keep_alive="60s", think=MODEL["think"], options=options)
        if tests:
            system, prompt = request["system"], request["prompt"]
            system += "\nUse the exact names and setup shown by the regression. Focus on clear, checkable examples."
        else:
            visible, initial, prompt, feedback = listing(request["prompt"], self.paths)
            if feedback.startswith("Nothing applied."):
                # A failed repair must not hide the last failing test or ask for a raw patch instead of JSON.
                if not self.feedback:
                    prompt += "\n\n" + feedback
            else:
                self.last_check = feedback
            if self.last_check:
                prompt += "\n\n" + self.last_check
            body["format"] = schema(self.paths, initial)
            system = CODE + ("\nEach module needs a change." if initial else
                             "\nYour edits have been applied. Use [] for a module that needs no further changes.")
            system += "\n" + self.feedback
        body["messages"] = [dict(role="system", content=system), dict(role="user", content=prompt)]
        wire = self.send(body, seconds)
        host.validate(wire)
        content = wire["reply"]
        reply, status = "", "length"
        if wire["reason"] == "length":
            if not tests:
                self.feedback = "The last proposal hit the length limit. Use smaller edits."
        elif tests:
            reply, status = content, "tests"
            if prompt.startswith("Language: javascript\n"):
                code = host.worker.test_source("javascript", content)
                if code:
                    reply = "{\n" + code + "}\n"
        else:
            self.feedback = ""
            try:
                reply, status = translate(content, visible, initial), "patch"
            except (ValueError, RecursionError) as exc:
                self.feedback = "Nothing applied. Correct this JSON edit error: " + str(exc)[:300]
                status = "invalid"
        self.counts[status] += 1
        return dict(wire, reply=reply, raw=content, request_body=digest(body), transport=digest(settings()))


def run(folder, one=False):
    cases = load(folder)
    with (folder / "plan.json").open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not (folder / "seal.json").exists(), "already sealed")
        seals, started = [], False
        for i, (case, path) in enumerate(zip(cases, host.paths(folder, cases)), 1):
            if not path.exists():
                if one and started:
                    return
                require(host.tasks.local_id(MODEL["model"]) == MODEL["local_id"], "wrong installed model")
                started = True
            record = host.attempt(case, path, ask=Transport(case, query))
            print(i, case["language"], record["final"]["terminal"], flush=True)
            require(record == read(path) and record["name"] == case["name"], "record mismatch")
            seals.append(digest(record))
        save(folder / "seal.json", dict(plan=digest(host.settings()), answers=seals))


def replay(folder):
    """Check selection, request bodies and conversion of each raw reply before the worker reruns its public checks."""
    cases = load(folder)
    records = [read(p) for p in host.paths(folder, cases)]
    require(read(folder / "seal.json") == dict(plan=digest(host.settings()), answers=list(map(digest, records))),
            "seal mismatch")
    replies, selections = Counter(), []
    for case, record in zip(cases, records):
        history = record["history"]
        model = Transport(case, None)
        selections.append(False)
        for i, event in enumerate(history):
            kind, response = event["kind"], event["response"]
            require((i == 0) == (kind == "select"), "unexpected selection")
            if response is None or kind not in host.OUTPUT:
                continue
            if kind == "select":
                require(response == model.selection, "automatic selection changed")
                selections[-1] = True
                continue
            wire = {k: response[k] for k in ("reason", "input_tokens", "output_tokens")}
            model.send = lambda *_, saved=dict(wire, reply=response["raw"]): saved
            require(model(host.action(case, history[:i]), 0) == response, "numbered edit response changed")
        replies.update(model.counts)
    return dict(replies), selections


def export(folder):
    replay(folder)
    host.export(folder)


def report(folder, scores):
    replies, selections = replay(folder)
    result = host.report(folder, scores)
    rows, totals = result["attempts"], result["totals"]
    answers = read(folder / "answers.json")
    for row, automatic, case in zip(rows, selections, load(folder)):
        count = row["stages"].pop("select")
        require(int(automatic) <= count <= 1, "invalid selection count")
        row["automatic"] = automatic
        row["calls"] -= count
        row["unmetered"] -= count - int(automatic)
        row["changed_files"] = len(answers[case["name"]])
    for key in ("calls", "unmetered", "automatic"):
        totals[key] = sum(row[key] for row in rows)
    require(sum(replies.values()) == totals["calls"] - totals["unmetered"], "missing model replies")
    return dict(result, plan=digest(settings()), replies=replies)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "run", "export", "report"):
        actions.add_argument("--" + name, type=Path, metavar="DIRECTORY")
    parser.add_argument("--public", type=Path)
    parser.add_argument("--scores", type=Path)
    parser.add_argument("--isolated-inference", action="store_true")
    parser.add_argument("--one", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    if args.prepare and args.public:
        prepare(args.prepare, args.public)
    elif args.run and args.isolated_inference:
        run(args.run, one=args.one)
    elif args.export:
        export(args.export)
    elif args.report and args.scores:
        print(json.dumps(report(args.report, read(args.scores)), indent=2))
    else:
        parser.error("use --public with --prepare, --isolated-inference with --run or --scores with --report")


if __name__ == "__main__":
    main()
