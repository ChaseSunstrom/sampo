"""Development rerun of the frozen workspace protocol with explicit Ollama calls.

Use a fresh directory. --prepare, --export and --report are offline. Only --run
with --isolated-inference calls the model. The original evidence stays immutable.
"""
import argparse
from collections import Counter
import datetime as dt
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import signal
import time

import smith_workspace_run as host
from smith_results import read, require
from smith_transfer_run import save

PLAN = Path(__file__).with_name("smith_workspace_tools_plan.json")
digest = host.fingerprint
TEMPERATURES = (0, 0.2, 0.35, 0.5)


def settings():
    return dict(parent=digest(host.settings()), transport=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                model=host.MODEL["model"], think="low", temperatures=list(TEMPERATURES), seed=host.MODEL["seed"])


def tool(name, description, argument, schema):
    parameters = dict(type="object", properties={argument: schema}, required=[argument], additionalProperties=False)
    return dict(type="function", function=dict(name=name, description=description, parameters=parameters))


READ = tool("read_files", "Read up to 35000 source bytes. Use inclusive line ranges on long files.", "files",
            dict(type="array", items=dict(type="object", properties=dict(path=dict(type="string"),
                 first=dict(type="integer"), last=dict(type="integer")), required=["path"], additionalProperties=False)))
PATCH = tool("apply_patch", "Submit all requested edits in one complete *** Begin Patch block.", "patch", dict(type="string"))
TEST = tool("submit_tests", "Submit one complete test file as source text.", "source", dict(type="string"))


def packet(request, turn, feedback):
    kind, prompt = request["kind"], request["prompt"]
    system = "Use exactly one of the supplied functions. There is no shell or repository browser.\n"
    if kind == "select":
        tools = [READ]
        system += ("Select all affected files and callers from the index. Use exact paths. Include imports and helpers. "
                   "Request only the necessary line ranges in large files. The total budget is 35000 UTF-8 bytes.")
    elif kind == "tests":
        tools = [TEST]
        system += request["system"] + "\nSend the test source in submit_tests."
    else:
        tools = [PATCH]
        if "No further READ calls." not in prompt:
            tools.append(READ)
            system += "If essential source is missing, use read_files once before applying a patch.\n"
        system += ("Implement the entire request. You may only modify source lines you have read. Keep unrelated "
                   "behavior. Call apply_patch with a minimal patch in this format:\n*** Begin Patch"
                   + request["system"].split("*** Begin Patch", 1)[1])
    if feedback:
        system += "\n" + feedback
    options = dict(num_ctx=host.MODEL["context"], num_predict=host.OUTPUT[kind], seed=host.MODEL["seed"] + turn,
                   temperature=TEMPERATURES[min(turn, len(TEMPERATURES) - 1)])
    return dict(model=host.MODEL["model"], messages=[dict(role="system", content=system), dict(role="user", content=prompt)],
                tools=tools, think="low", stream=False, keep_alive="60s", options=options)


def decode(body, message, kind):
    """Translate exactly one offered call. Never run a tool or touch a path at this boundary."""
    calls = message.get("tool_calls") or []
    if not calls:
        # A text-only answer is still subject to the same reader and public checks.
        text = message.get("content", "")
        return (text, "text") if isinstance(text, str) and text.strip() else ("", "empty")
    if not isinstance(calls, list) or len(calls) != 1 or not isinstance(calls[0], dict):
        return "", "invalid"
    call = calls[0].get("function")
    if not isinstance(call, dict) or call.get("name") not in [t["function"]["name"] for t in body["tools"]]:
        return "", "unavailable"
    name, args = call["name"], call.get("arguments")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except (ValueError, RecursionError):
            return "", "invalid"
    if not isinstance(args, dict):
        return "", "invalid"
    if name == "read_files" and set(args) == {"files"} and isinstance(args["files"], list):
        prefix = "" if kind == "select" else "READ\n"
        return prefix + json.dumps(args["files"]), name
    key = {"apply_patch": "patch", "submit_tests": "source"}.get(name)
    if key and set(args) == {key} and isinstance(args[key], str) and args[key].strip():
        return args[key], name
    return "", "invalid"


def query(body, seconds):
    def expired(*_):
        raise TimeoutError("task deadline")
    require(host.tasks.local_id(body["model"]) == host.MODEL["local_id"], "local model changed")
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=seconds)
    previous = signal.signal(signal.SIGALRM, expired)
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
    require(data["model"] == body["model"] and data["done"], "incomplete or unexpected response")
    message = data["message"]
    require(isinstance(message, dict), "invalid local message")
    return dict(message={k: message[k] for k in ("content", "tool_calls") if k in message},
                reason=data["done_reason"], input_tokens=data["prompt_eval_count"], output_tokens=data["eval_count"])


class Transport:
    def __init__(self, send):
        self.send = send
        self.counts = Counter()
        self.turns = Counter()
        self.feedback = {}

    def __call__(self, request, seconds):
        kind = request["kind"]
        phase = "code" if kind == "repair" else kind
        body = packet(request, self.turns[phase], self.feedback.get(phase))
        self.turns[phase] += 1
        wire = self.send(body, seconds)
        reply, result = decode(body, wire["message"], kind)
        if wire["reason"] == "length":
            reply, result = "", "length"
        self.counts[result] += 1
        self.feedback[phase] = {
            "length": "The last reply hit the output limit. Submit a shorter answer with only essential changes.",
            "unavailable": "The last function does not exist here. Call one of the provided functions only.",
            "empty": "The last reply was empty. Use the supplied function to submit your answer.",
            "invalid": "Send exactly one function call with its required arguments.",
        }.get(result, "")
        return dict(reply=reply, request_body=digest(body), wire=wire, transport=digest(settings()),
                    reason=wire["reason"], input_tokens=wire["input_tokens"], output_tokens=wire["output_tokens"])


def load(folder):
    require(read(PLAN) == settings() == read(folder / "transport.json"), "tool protocol mismatch")
    return host.load(folder)


def prepare(folder, public):
    require(read(PLAN) == settings(), "freeze tool settings first")
    host.prepare(folder, public)
    save(folder / "transport.json", settings())


def run(folder, stop_at=None):
    cases = load(folder)
    with (folder / "plan.json").open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not (folder / "seal.json").exists(), "already sealed")
        require(host.tasks.local_id(host.MODEL["model"]) == host.MODEL["local_id"], "wrong installed model")
        seals = []
        for i, (case, path) in enumerate(zip(cases, host.paths(folder, cases)), 1):
            if stop_at is not None and not path.exists() and time.time() + host.SECONDS + 15 >= stop_at:
                print("Paused before task", i, flush=True)
                return
            record = host.attempt(case, path, ask=Transport(query))
            require(record == read(path) and record["name"] == case["name"], "record mismatch")
            seals.append(digest(record))
            print(i, case["language"], record["final"]["terminal"], flush=True)
        save(folder / "seal.json", dict(plan=digest(host.settings()), answers=seals))


def replay(folder):
    cases = load(folder)
    records = [read(path) for path in host.paths(folder, cases)]
    require(read(folder / "seal.json") == dict(plan=digest(host.settings()), answers=list(map(digest, records))),
            "seal mismatch")
    counts = Counter()
    for case, record in zip(cases, records):
        history = record["history"]
        responses = iter(e["response"] for e in history if e["kind"] in host.OUTPUT and e["response"] is not None)
        transport = Transport(lambda *_: next(responses)["wire"])
        for i, event in enumerate(history):
            if event["kind"] in host.OUTPUT and event["response"] is not None:
                request = host.action(case, history[:i])
                require(transport(request, 0) == event["response"], "tool response changed")
        counts.update(transport.counts)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "run", "export", "report"):
        actions.add_argument("--" + name, type=Path, metavar="DIRECTORY")
    parser.add_argument("--public", type=Path)
    parser.add_argument("--scores", type=Path)
    parser.add_argument("--isolated-inference", action="store_true")
    parser.add_argument("--stop-at", help="UTC deadline, checked between tasks")
    args = parser.parse_args()
    os.umask(0o077)
    if args.prepare and args.public:
        prepare(args.prepare, args.public)
    elif args.run and args.isolated_inference:
        until = dt.datetime.fromisoformat(args.stop_at) if args.stop_at else None
        if until and until.utcoffset() != dt.timedelta():
            parser.error("--stop-at needs a UTC timestamp with offset")
        run(args.run, until.timestamp() if until else None)
    elif args.export:
        replay(args.export)
        host.export(args.export)
    elif args.report and args.scores:
        counts = replay(args.report)
        report = host.report(args.report, read(args.scores))
        print(json.dumps(dict(report, plan=digest(settings()), replies=counts), indent=2))
    else:
        parser.error("use --public with --prepare, --isolated-inference with --run or --scores with --report")


if __name__ == "__main__":
    main()
