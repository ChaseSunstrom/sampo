"""A worker shaped to how local models write code, on the frozen 6 + 8 Ledger cases.

Three differences from smith_compact. It reads the patch styles the models were trained on and, when one does
not apply, says exactly which lines were not found and asks again. It lets the model reason at length. Before it
accepts an answer it has the model write tests from the request alone, in a context that never saw the answer,
and a failing one is weighed against the request's words before it may ask for a repair.

The patch reader decides on form only. The held-out tests are read once, after the worker has stopped.
"""
import argparse
import http.client
import json
import os
from pathlib import Path
import re
import time
import urllib.parse

import smith_compact as compact
import smith_holdout as extra
import smith_tasks as tasks

SECONDS = 1800  # for one case, model time and checks together
TURNS = 8  # answers that may change the code
SUITES = 1  # test files written from the request: a second one caught nothing the first had missed (bench/smith_gate.py)
FRESH = 5  # the turn that begins again when no answer has passed the visible tests
WHOLE = """

Do not write a patch this time. For each file you change, write a line *** Write File: package/module.py and below it the
complete new file, every line of it, with no markers in front of the lines."""
LADDER = ("low", "medium", "high")  # how long the model reasons: a quick answer first, more after each one that fails
SYSTEM = """You change a small Python package. Implement every sentence of the request, with its validation, edge cases,
error messages and every caller. Keep unrelated code and behaviour. Use the standard library only.
Answer with one patch and nothing else:
*** Begin Patch
*** Update File: package/module.py
@@
 three unchanged lines, copied exactly
-a removed line
+an added line
 three unchanged lines, copied exactly
*** Add File: package/new_module.py
+every line of the new file
*** End Patch
Start each separate change in a file with its own @@ line. Do not change tests."""
TESTER = """You write tests for a change that someone else will make to a small Python package. You see the request and the
package before the change. Write one file of unittest tests that checks each sentence of the request, at its limits
as well as in the plain case. Work out each expected value from the request's words. Do not test anything the
request does not state. At most 15 tests, one for each promise, with the limit cases inside it. Quote the sentence a test checks in its docstring.
Answer with the complete Python file in one ```python block and nothing else."""
JUDGE = """A test written from a request fails on an implementation. Decide which of the two contradicts the request's words.
Work the expected value out yourself from the request first. Answer with JSON only:
{"wrong": "code" or "test", "sentence": "the sentence of the request that decides it", "why": "one sentence"}"""

_FILE = re.compile(r"^(?:\*\*\* (?:Update|Add|Write) File: |@@ file |\+\+\+ (?:b/)?)([A-Za-z_]\w*/[A-Za-z_]\w*\.py)(?:[ \t]*\*\*\*)?[ \t]*$")
_NOISE = re.compile(r"^(?:\*\*\* (?:Begin|End)\b.*|@@ end|```\w*|--- .*|diff --git .*|index [0-9a-f]+\.\..*)[ \t]*$")


class PatchError(ValueError):
    """What the model is told when its answer cannot be applied. unchanged: it could be, and left everything as it was."""

    def __init__(self, why, unchanged=False):
        super().__init__(why)
        self.unchanged = unchanged


def _hunks(lines):
    """[(lines it expects, lines it leaves)] of a file's section. A line with no marker counts as unchanged."""
    out, before, after = [], [], []

    def close():
        if before != after:
            out.append((list(before), list(after)))
        before.clear()
        after.clear()
    for line in lines:
        if line.startswith("@@"):
            close()
            continue
        mark, body = (line[0], line[1:]) if line[:1] in ("+", "-", " ") else (" ", line)
        if mark != "+":
            before.append(body)
        if mark != "-":
            after.append(body)
    close()
    return out


def _shared(before, after):
    """How many lines the two begin and end with in common: the context a loose match may do without."""
    head = 0
    while head < min(len(before), len(after)) and before[head] == after[head]:
        head += 1
    tail = 0
    while tail < min(len(before), len(after)) - head and before[-1 - tail] == after[-1 - tail]:
        tail += 1
    return head, tail


def _place(source, before, after, start):
    """(index, lines matched, replacement) for one hunk, or None. Exact lines first, then lines that differ in their
    outer blanks, then the same with context dropped from the ends. A place must be the only one of its kind."""
    head, tail = _shared(before, after)
    for drop in range(max(head, tail) + 1):
        a, b = min(drop, head), min(drop, tail)
        old, new = before[a:len(before) - b], after[a:len(after) - b]
        if not any(x.strip() for x in old):
            continue
        for same in (lambda x: x, str.strip):
            want = [same(x) for x in old]
            at = [i for i in range(len(source) - len(old) + 1) if [same(x) for x in source[i:i + len(old)]] == want]
            later = [i for i in at if i >= start]
            if len(at) > 1 and len(later) == 1:
                at = later
            if len(at) != 1:
                continue
            i = at[0]
            shift = next((len(s) - len(s.lstrip()) - (len(x) - len(x.lstrip()))
                          for s, x in zip(source[i:], old) if x.strip()), 0)
            return i, len(old), _fitted(source[i:i + len(old)], old, new, shift)
    lines = [i for i, s in enumerate(source) if s.strip()]  # last: the same lines with other blank lines between them
    want = [x.strip() for x in before if x.strip()]
    at = [k for k in range(len(lines) - len(want) + 1) if want and [source[i].strip() for i in lines[k:k + len(want)]] == want]
    if len(at) != 1:
        return None
    i, last = lines[at[0]], lines[at[0] + len(want) - 1]
    first = next(x for x in before if x.strip())
    shift = len(source[i]) - len(source[i].lstrip()) - (len(first) - len(first.lstrip()))
    fixed = _fitted(source[i:last + 1], before, _trim(after), shift)
    return i, last + 1 - i, [x for n, x in enumerate(fixed) if x.strip() or n < 2 or fixed[n - 1].strip() or fixed[n - 2].strip()]


def _fitted(place, old, new, shift):
    """The new lines at the file's own indentation: an unchanged line as the file has it, another moved by shift."""
    out = []
    for x in new:
        hit = x if x in place else next((s for s in place if s.strip() == x.strip()), None) if x.strip() and x in old else None
        if hit is not None and x in old:
            out.append(hit)
        elif shift > 0:
            out.append(" " * shift + x if x.strip() else x)
        else:
            out.append(x[min(-shift, len(x) - len(x.lstrip())):])
    return out


def _sections(reply):
    text = re.sub(r"(?s)<think>.*?</think>", "", reply.replace("\r\n", "\n"))
    out, path = [], None
    for line in text.split("\n"):
        if m := _FILE.match(line):
            path = m[1]
            out.append((path, []))
        elif _NOISE.match(line):
            continue
        elif path:
            out[-1][1].append(line)
    return [(p, _trim(b)) for p, b in out]


def _trim(lines):
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    while lines and not lines[0].strip():
        lines = lines[1:]
    return lines


def read_patch(source, reply):
    """The package after the answer. PatchError names what could not be placed; nothing is applied in part."""
    package, = {p.split("/")[0] for p in source}
    result, sections = dict(source), _sections(reply)
    if not sections:
        raise PatchError("The answer names no file. Begin each file's part with *** Update File: package/module.py")
    for path, body in sections:
        if not path.startswith(package + "/"):
            raise PatchError(f"{path} is not a module of the {package} package")
        if not body:
            raise PatchError(f"{path}: its part of the patch is empty")
        old = result.get(path)
        if old is None:
            if any(x.startswith("-") for x in body):
                raise PatchError(f"{path} does not exist, so no line can be removed from it")
            added = [x for x in body if not x.startswith("@@")]
            plus = all(x[:1] == "+" or not x.strip() for x in added)
            result[path] = "\n".join(x[1:] if plus else x for x in added) + "\n"
            continue
        if not any(x[:1] in ("+", "-") or x.startswith("@@") for x in body):
            result[path] = "\n".join(body) + "\n"  # the whole file
            continue
        lines, cursor = old.rstrip("\n").split("\n"), 0
        hunks = _hunks(body)
        # a line with no marker at all that the file does not have can only be meant as new; one marked unchanged is misquoted
        bare = {x for x in body if x[:1] not in ("", "+", "-", " ", "@")} - {x[1:] for x in body if x[:1] == "-"}
        if not hunks:
            continue  # a file named and left as it was says nothing against the others
        for n, (before, after) in enumerate(hunks, 1):
            if not any(x.strip() for x in before):
                raise PatchError(f"{path}, change {n}: it gives no unchanged or removed line, so its place is unknown")
            here = {x.strip() for x in lines}
            known = [x for x in before if not (x.strip() and x in bare and x.strip() not in here)]
            spot = _place(lines, known, after, cursor) if any(x.strip() for x in known) else None
            if spot is None and known != before:
                spot = _place(lines, before, after, cursor)
            if spot is None:
                missing = next((x for x in before if x.strip() and x.strip() not in here), None)
                raise PatchError(f"{path}, change {n}: " + (
                    f"this line is not in the current file: {missing.strip()!r}" if missing else
                    "its unchanged and removed lines are in the file, but not together, or in more than one place: copy more lines around it"))
            i, size, new = spot
            lines[i:i + size] = new
            cursor = i + len(new)
        result[path] = "\n".join(lines) + "\n"
    if result == source:
        raise PatchError("The patch leaves every file as it was", unchanged=True)
    if len(result) > 32 or sum(len(s.encode()) for s in result.values()) > sum(len(s.encode()) for s in source.values()) + 64_000:
        raise PatchError("The package has grown too large")
    for path, text in result.items():
        try:
            compile(text, path, "exec", dont_inherit=True)
        except (SyntaxError, ValueError) as e:
            raise PatchError(f"{path} would not parse after the patch: line {getattr(e, 'lineno', '?')}: {getattr(e, 'msg', e)}") from None
    return result


def listing(source):
    return "\n\n".join(f"=== {p}\n{s.rstrip()}" for p, s in sorted(source.items()))


def call(config, messages, seconds, temperature=None, seed=None, effort=None):
    body = dict(model=config["model"], messages=messages, stream=False, think=effort if effort and isinstance(config["think"], str) else config["think"], keep_alive="5m",
                options=dict(num_ctx=config["context"], num_predict=config["output"],
                             temperature=config["temperature"] if temperature is None else temperature,
                             seed=config["seed"] if seed is None else seed))
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=max(1, seconds))
    try:
        conn.request("POST", "/api/chat", json.dumps(body), {"Content-Type": "application/json"})
        response = conn.getresponse()
        data = json.loads(response.read(2**22))
        if response.status != 200:
            raise RuntimeError(f"local model HTTP {response.status}: {str(data.get('error'))[:200]}")
    finally:
        conn.close()
    if data.get("model") != config["model"] or not data.get("done"):
        raise RuntimeError("another model answered, or the answer is unfinished")
    return dict(reply=data["message"]["content"], reason=data.get("done_reason"),
                input_tokens=data.get("prompt_eval_count", 0), output_tokens=data.get("eval_count", 0))


FINAL = "<|start|>assistant<|channel|>final<|message|>"
THINK, ANSWER = 20000, 9000  # tokens for reasoning before it is asked to answer, and for the answer


def harmony(messages, effort):
    """The conversation in gpt-oss's own format. The model file carries no template: Ollama writes this one itself."""
    text = ("<|start|>system<|message|>You are ChatGPT, a large language model trained by OpenAI.\nKnowledge cutoff: 2024-06\n\n"
            f"Reasoning: {effort}\n\n# Valid channels: analysis, commentary, final. Channel must be included for every message.<|end|>")
    for m in messages:
        body = re.sub(r"<\|\w+\|>", "", m["content"])
        text += (f"<|start|>developer<|message|># Instructions\n\n{body}<|end|>" if m["role"] == "system"
                 else f"<|start|>{m['role']}<|message|>{body}<|end|>")
    return text


def final_part(text):
    """The answer in the model's output, without its reasoning; None when it has not begun to answer."""
    m = re.search(r"<\|channel\|>final(?: <\|constrain\|>\w+)?<\|message\|>(.*)", text, re.S)
    return re.split(r"<\|(?:return|end|start)\|>", m[1])[0] if m else None


def serve_call(config, messages, seconds, temperature=None, seed=None, effort=None):
    """The same question to a llama-server of one slot on this machine (--port). Ollama splits the card's memory over four
    slots, so one answer gets a quarter of the window: there gpt-oss:20b spent 11,884 tokens thinking and was cut off.
    Reasoning that reaches THINK tokens is closed, and the model answers from what it has worked out."""
    end = time.monotonic() + seconds
    prompt = harmony(messages, effort or config["think"])

    def ask(text, tokens):
        body = dict(prompt=text, n_predict=tokens, stream=False, cache_prompt=True, stop=["<|return|>", "<|call|>"],
                    temperature=config["temperature"] if temperature is None else temperature,
                    seed=config["seed"] if seed is None else seed)
        conn = http.client.HTTPConnection("127.0.0.1", config["port"], timeout=max(1, end - time.monotonic()))
        try:
            conn.request("POST", "/completion", json.dumps(body), {"Content-Type": "application/json", "Authorization": "Bearer local-eval"})
            response = conn.getresponse()
            data = json.loads(response.read(2**23))
            if response.status != 200:
                raise RuntimeError(f"local server HTTP {response.status}: {str(data.get('error'))[:200]}")
            return data
        finally:
            conn.close()
    first = ask(prompt + "<|start|>assistant", THINK)
    text, used, reason = first["content"], first["tokens_predicted"], first.get("stop_type")
    reply = final_part(text)
    if reply is None or reason == "limit":
        text = text if reply is not None else re.sub(r"<\|end\|>\s*$", "", text) + "<|end|>" + FINAL
        more = ask(prompt + "<|start|>assistant" + text, ANSWER)
        used, reason = used + more["tokens_predicted"], more.get("stop_type")
        text += more["content"]
        reply = final_part(text)
    return dict(reply=reply or "", reason="length" if reason == "limit" else "stop", thinking=text[:200_000],
                input_tokens=first["tokens_evaluated"], output_tokens=used)


def lan_call(config, messages, seconds, temperature=None, seed=None, effort=None, tools=None, think=True):
    """One answer from the user's own server on their network (an OpenAI-style address ending in /v1). Its key stays in
    the environment. The model reasons unless think is False; `effort` only sets how much it may write."""
    url, end = urllib.parse.urlsplit(config["url"]), time.monotonic() + seconds
    body = dict(model=config["model"], messages=messages, stream=True, stream_options={"include_usage": True},
                max_tokens={"low": 16000}.get(effort, 32000),
                temperature=config["temperature"] if temperature is None else temperature, seed=config["seed"] if seed is None else seed)
    if tools:
        body["tools"] = tools
    if not think:
        body["chat_template_kwargs"] = {"enable_thinking": False}
    for wait in (5, 20, 60, 120, 240, None):  # a proxy in front of the server may drop a call: a long wait for a whole answer, so it is streamed
        conn = http.client.HTTPSConnection(url.hostname, url.port, timeout=max(1, min(300, end - time.monotonic())))
        try:
            conn.request("POST", url.path.rstrip("/") + "/chat/completions", json.dumps(body),
                         {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("LLM_API_KEY", "")})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError(f"model server HTTP {response.status}: {response.read(300).decode(errors='replace')}")
            return streamed(response, config["model"], end)
        except (OSError, RuntimeError, http.client.HTTPException):
            if wait is None or end - time.monotonic() < wait + 60:
                raise
            time.sleep(wait)
        finally:
            conn.close()


def streamed(lines, model, end):
    """One whole answer from an event stream; an unfinished one is an error, never a short answer."""
    reply, thinking, reason, usage, calls = [], [], None, {}, {}
    for line in lines:
        if time.monotonic() > end:
            raise TimeoutError("no time left")
        if not line.startswith(b"data:") or line[5:].strip() == b"[DONE]":
            continue
        data = json.loads(line[5:])
        if data.get("error"):
            raise RuntimeError(f"model server: {str(data['error'])[:200]}")
        if data.get("model") != model:
            raise RuntimeError("another model answered")
        usage = data.get("usage") or usage
        for choice in data.get("choices") or ():
            delta = choice.get("delta") or {}
            reply.append(delta.get("content") or "")
            thinking.append(delta.get("reasoning") or delta.get("reasoning_content") or "")
            for part in delta.get("tool_calls") or ():
                call, said = calls.setdefault(part.get("index", 0), dict(name="", arguments="")), part.get("function") or {}
                call["name"] = call["name"] or said.get("name") or ""
                call["arguments"] += said.get("arguments") or ""
            reason = choice.get("finish_reason") or reason
    if reason is None:
        raise RuntimeError("the answer stopped before its end")
    return dict(reply="".join(reply), reason=reason, thinking="".join(thinking)[:200_000],
                input_tokens=usage.get("prompt_tokens", 0), output_tokens=usage.get("completion_tokens", 0),
                **(dict(calls=[calls[i] for i in sorted(calls)]) if calls else {}))


def _failures(detail):
    """{test name: its part of unittest's output}."""
    out = {}
    for part in re.split(r"(?m)^={70}$", detail)[1:]:
        if m := re.match(r"\s*(?:FAIL|ERROR): (\w+)", part):
            out[m[1]] = part.split("\n" + "-" * 70 + "\nRan ")[0].strip()[-1500:]
    return out


def _suite(reply):
    """The test file in an answer, or None when it is no usable unittest file."""
    m = re.search(r"(?ms)^```(?:python|py)?[ \t]*\n(.*?)^```", reply + "\n")
    text = (m[1] if m else reply).strip() + "\n"
    try:
        compile(text, "tests/test_spec.py", "exec", dont_inherit=True)
    except (SyntaxError, ValueError):
        return None
    return text if re.search(r"(?m)^\s+def test_\w+", text) and "unittest" in text else None


def _only(text, names):
    """The suite with every other test renamed out of discovery."""
    return re.sub(r"(?m)^(\s+def )(test_\w+)", lambda m: m[0] if m[2] in names else m[1] + "off_" + m[2], text)


class Worker:
    """One case. ask(messages, seconds, temperature, seed) and verify(source, tests, timeout) are the only ways out."""

    def __init__(self, request, base, visible, public, ask, log, verify=tasks.verify, clock=time.monotonic):
        self.request, self.base, self.visible, self.public = request.strip(), base, visible, public
        self.ask, self.log, self.verify, self.clock = ask, log, verify, clock
        self.end = clock() + SECONDS

    def left(self):
        return self.end - self.clock()

    def say(self, kind, system, user, **options):
        if self.left() < 5:
            raise TimeoutError("no time left")
        self.log(dict(event="request", kind=kind, messages=[system, user]))
        got = self.ask([dict(role="system", content=system), dict(role="user", content=user)], self.left(), **options)
        self.log(dict(event="answer", kind=kind, **got))
        return got

    def check(self, source, tests, kind):
        ok, detail = self.verify(source, tests, max(1, min(20, self.left())))
        self.log(dict(event="check", kind=kind, passed=ok, detail=detail))
        return ok, detail

    def prompt(self, current, problem):
        parts = ["Request\n" + self.request, "Current files\n" + listing(current)]
        if self.public:
            parts.append("Example test the change must pass\n" + self.public.strip())
        if problem:
            parts.append(problem)
        parts.append("Answer with the patch against the current files.")
        return "\n\n".join(parts)

    def spec_tests(self):
        """Suites written from the request and the old package: the writer never sees an answer."""
        out = []
        user = "Request\n" + self.request + "\n\nPackage before the change\n" + listing(self.base)
        for n in range(SUITES + 1):  # one more try for a file that does not parse
            if len(out) == SUITES:
                break
            got = self.say("tests", TESTER, user, temperature=0.6, seed=100 + n, effort="medium")
            if text := _suite(got["reply"]):
                out.append([f"tests/test_spec_{n}.py", text])
        return out

    def upheld(self, source, suites, again=False):
        """The failures of the spec tests that the request's words bear out, each with its sentence. A test judged wrong
        is switched off for the rest of the case. again: the coder was shown them and changed nothing, so each is judged
        once more, at length and by another draw."""
        report = []
        for suite in suites:
            name, text = suite
            ok, detail = self.check(source, {name: text}, "spec")
            if ok:
                continue
            failed = _failures(detail)
            if not failed:  # it does not load, or nothing of it is left: it says nothing of the code
                suite[1] = ""
                continue
            for test, output in list(failed.items())[:4]:
                got = self.say("judge", JUDGE, "Request\n" + self.request + "\n\nImplementation\n" + listing(source)
                               + "\n\nTest file\n" + text + "\n\nFailing test and its output\n" + output, effort="high" if again else "medium",
                               **(dict(temperature=0.5, seed=7) if again else {}))
                m = re.search(r"\{.*\}", got["reply"], re.S)
                try:
                    verdict = json.loads(m[0]) if m else {}
                except ValueError:
                    verdict = {}
                if verdict.get("wrong") == "code":
                    report.append(f"{output}\nThe request says: {verdict.get('sentence', '')}\n{verdict.get('why', '')}")
                else:
                    keep = set(re.findall(r"(?m)^\s+def (test_\w+)", suite[1])) - {test}
                    suite[1] = _only(suite[1], keep) if keep else ""
        suites[:] = [s for s in suites if s[1]]
        return report

    def solve(self):
        """(source, how it ended): verified needs the visible tests and every spec test the request bears out."""
        current, best, suites, misses = self.base, None, None, 0
        failing, refused, stood, fewest = "", "", False, 0  # what the held code fails, why the last answer was refused
        try:
            for turn in range(TURNS):
                if turn == FRESH and best is None:  # repairs of a wrong start pile up: begin again from the old package
                    current, failing, refused, misses = self.base, "", "", 0
                got = self.say("code", SYSTEM, self.prompt(current, "\n\n".join(x for x in (failing, refused) if x)),
                               temperature=None if turn < 3 else 0.5, seed=42 + turn, effort=LADDER[min(turn, len(LADDER) - 1)])
                try:
                    if got["reason"] == "length":
                        raise PatchError("The answer was cut off: write a smaller patch")
                    current = read_patch(current, got["reply"])
                except PatchError as e:
                    self.log(dict(event="patch", error=str(e)))
                    misses += 1
                    refused = f"Your last patch was not applied. {e}\n\nYour last answer\n{got['reply'][-6000:]}" + (WHOLE if misses > 1 else "")
                    if best is None or stood or current is not best or not (e.unchanged or not got["reply"].strip()):
                        continue
                    stood = True
                else:
                    refused, misses = "", 0
                    ok, detail = self.check(current, self.visible, "visible")
                    if not ok:
                        failing = "The files now hold your last change, and these tests fail\n" + detail
                        continue
                    if suites is None:
                        suites = self.spec_tests()
                report = self.upheld(current, suites, again=bool(refused))
                if not report:
                    return current, "verified"
                if best is None or len(report) <= fewest:
                    best, fewest = current, len(report)
                failing = ("The files now hold your last change. The tests of the package pass. These tests, written from the request, fail\n"
                           + "\n\n".join(report)[:6000])
        except TimeoutError:
            return best or current, "timeout"
        except (OSError, RuntimeError, KeyError, ValueError, http.client.HTTPException) as e:
            self.log(dict(event="error", error=str(e)[:500]))
            return best or current, "error"
        return best or current, "exhausted"


def grade(task, tests, source, base):
    """The held-out tests are read here alone, after the worker has stopped."""
    out = dict(regressions=tasks.check(source, tests), held_out=tasks.check(source, {task["hidden"]: task["tests"]}))
    if task["name"] in tasks.EXAMPLES:
        out["example"] = tasks.check(source, {"tests/test_contract.py": tasks.example(task["name"])})
    return dict(out, passed=source != base and all(out.values()))


def cases():
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    for name, mode, _ in compact.matrix("six", None):
        yield lookup[name], mode, tasks.BASE, tasks.regressions(name)
    for name in extra.NAMES:
        base, tests = extra.fixtures(lookup[name])
        yield lookup[name], "request", base, tests


def caller(config):
    return lan_call if config.get("url") else serve_call if config["port"] else call


def run(folder, config, only=()):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    (folder / "plan.json").write_text(json.dumps(config, indent=1))
    rows = []
    for n, (task, mode, base, tests) in enumerate(cases(), 1):
        if only and n not in only:
            continue
        place = folder / f"{n:02d}-{task['name']}"
        if (place / "score.json").exists():
            rows.append(json.loads((place / "score.json").read_text()))
            continue
        place.mkdir(mode=0o700, exist_ok=True)
        public = tasks.example(task["name"]) if mode == "example" else ""
        visible = {**tests, **({"tests/test_contract.py": public} if public else {})}
        spent = dict(calls=0, input_tokens=0, output_tokens=0)
        with (place / "events.jsonl").open("w") as stream:
            def log(row):
                print(json.dumps(row), file=stream, flush=True)
                if row["event"] == "answer":
                    spent["calls"] += 1
                    spent["input_tokens"] += row["input_tokens"]
                    spent["output_tokens"] += row["output_tokens"]
            start = time.monotonic()
            source, terminal = Worker(task["message"], base, visible, public,
                                      lambda m, s, **o: caller(config)(config, m, s, **o), log).solve()
            seconds = round(time.monotonic() - start, 1)
        (place / "candidate.json").write_text(json.dumps(source))
        row = dict(case=n, task=task["name"], mode=mode, terminal=terminal, seconds=seconds, **spent, **grade(task, tests, source, base))
        (place / "score.json").write_text(json.dumps(row))
        rows.append(row)
        print(json.dumps(row), flush=True)
    rows = [json.loads(p.read_text()) for p in sorted(folder.glob("*/score.json"))]  # every case in the folder, whichever process ran it
    solved = {r["task"] for r in rows if r["passed"]}
    total = dict(cases=len(rows), passed=sum(r["passed"] for r in rows), tasks=len({r["task"] for r in rows}), tasks_passed=len(solved),
                 false_verified=sum(r["terminal"] == "verified" and not r["passed"] for r in rows),
                 tokens=sum(r["input_tokens"] + r["output_tokens"] for r in rows), seconds=round(sum(r["seconds"] for r in rows)))
    (folder / "summary.json").write_text(json.dumps(total, indent=1))
    print(json.dumps(total), flush=True)
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--model", default="gpt-oss:20b")
    parser.add_argument("--think", default="high", help="high, medium, low, true or false, as the model takes it")
    parser.add_argument("--evidence", type=Path, required=True, help="a private folder for the traces and scores")
    parser.add_argument("--cases", type=int, nargs="*", default=(), help="only these numbers, 1 to 14")
    parser.add_argument("--context", type=int, default=16384, help="tokens for one call; the server holds four of these on the card")
    parser.add_argument("--port", type=int, default=0, help="a llama-server on this machine that holds --model in one slot; 0 asks Ollama")
    parser.add_argument("--url", default="", help="the user's own model server on their network, https and ending in /v1; its key is LLM_API_KEY")
    parser.add_argument("--allow-local-eval", action="store_true", required=True)
    args = parser.parse_args()
    os.umask(0o077)
    think = {"true": True, "false": False}.get(args.think, args.think)
    run(args.evidence, dict(model=args.model, local_id="" if args.url else tasks.local_id(args.model), url=args.url, think=think, port=args.port, context=args.context, output=args.context - 4500,
                            temperature=0, seed=42, seconds=SECONDS, turns=TURNS, suites=SUITES), args.cases)


if __name__ == "__main__":
    main()
