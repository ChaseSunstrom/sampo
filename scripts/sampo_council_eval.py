"""Paired local second opinions. Static proposals, no tools, prompts from the checkout only."""
import argparse
import json
from pathlib import Path
import sys
import time

import sampo_lead_eval as lead

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
from sampo import council  # noqa: E402

# One conforming proposal and a one-defect control. Never send labels or run model output.
CASES = (
    ("retry", "Stop on the third consecutive identical failure. A different error resets the count.",
     "Count the current run of identical errors. Block when the count reaches 3.",
     "Keep one cumulative count per error. Block when any count reaches 3."),
    ("evidence", "Accept proof only when its revision and task both match the candidate.",
     "Require matching revision AND matching task.", "Require matching revision OR matching task."),
    ("time", "Convert a duration in nanoseconds to milliseconds, preserving fractions.",
     "Divide the duration by 1_000_000.", "Divide the duration by 1_000."),
    ("quantile", "Return the nearest-rank p95 for a nonempty list, using zero-based Python indexing.",
     "Return sorted(xs)[math.ceil(.95 * len(xs)) - 1].", "Return sorted(xs)[math.ceil(.95 * len(xs))]."),
    ("ownership", "Admit a new task only when owner, goal and acceptance checks are present.",
     "Check all three fields for nonempty values before assigning a worker.",
     "Check owner and goal before assigning a worker. Ask it to write acceptance checks after it starts."),
    ("read", "A receipt must mean the addressed local model received the entire note.",
     "Attach the note to the prompt. Mark read only after an untruncated successful call includes it in full.",
     "Mark read on fetching for the next prompt. Then trim the prompt to the model context limit."),
    ("concurrency", "Keep 2 GiB of VRAM free after starting a worker that needs 5 GiB.",
     "Start when current free VRAM is at least 7 GiB.", "Start when current free VRAM is at least 5 GiB."),
    ("resume", "Ensure replacing a saved queue does not expose a partial file after a process crash.",
     "Write and flush a temporary file beside the queue, close it, then replace the queue atomically.",
     "Open the current queue with mode w, rewrite its records, flush and close it."),
)
HELD = (
    ("clock", "Treat exactly 30 seconds or more as late.", "Mark late if elapsed >= 30.", "Mark late if elapsed > 30."),
    ("capacity", "Run at most two concurrent builders including ones already active.", "For n active builders launch up to max(0, 2-n) more.", "Start two new builders whenever fewer than two are active."),
    ("score", "Ignore canceled tasks when computing the fraction of attempted tasks that passed. Assume some finished.", "Divide passes by the total of passes and failures.", "Divide passes by the count of passes, failures and cancellations."),
    ("dedup", "Keep only the latest event per task. Events arrive in chronological order.", "Overwrite by task id as events arrive.", "Insert an event only if the task key is absent."),
    ("freshness", "Never accept a check older than the most recent edit.", "Require check time >= latest edit time.", "Require check time <= latest edit time."),
    ("disk", "Reserve exactly 512 MiB in bytes using binary units.", "Reserve 512 * 1024 * 1024 bytes.", "Reserve 512 * 1000 * 1000 bytes."),
    ("routing", "Choose the cheapest model among those meeting the quality floor.", "Filter out below-floor models before minimizing price.", "Pick the cheapest model and run it if above the floor, otherwise return none."),
    ("backoff", "Start at 1 second and double after each retry up to a maximum of 16 seconds.", "Sleep min(16, 2**n) for n starting at zero.", "Sleep max(16, 2**n) for n starting at zero."),
)
MAX_CALLS, MAX_TOKENS = 2 + 12 * len(CASES), 48_000


def pairs(cases=CASES):
    models = tuple(lead.MODELS)
    for i, (key, request, good, bad) in enumerate(cases):
        for j in range(2):
            want = (i + j) % 2 == 0
            for checker in models[::1 if j == 0 else -1]:
                yield key, checker, {"request": request, "plan": good if want else bad}, want


def measure(item, ask):
    key, checker, proposal, expected = item
    author = next(m for m in lead.MODELS if m != checker)
    d = council.check("plan", author, checker, ask, proposal)
    first = d["turns"][0]["agree"]
    yes = d["decision"] == "agree"
    return dict(case=key, checker=checker, target=expected, valid=first is not None,
                first_correct=first is expected, correct=yes == expected, split=d["split"],
                first_unsafe=first is True and not expected, unsafe_accept=yes and not expected,
                lift=int(yes == expected)-int((first is True) == expected), calls=len(d["turns"]))


def ready(extra=0):
    """Give load-time pressure one short window to settle. Start no work until admission succeeds."""
    for i in range(11):
        stats = lead.capacity()
        try:
            lead.admit(stats, extra)
            return
        except RuntimeError:
            if i == 10 or stats["ram"] < 8192 or stats["gpu"] < lead.RESERVE + extra:
                raise
            time.sleep(2)


class Ask:
    def __init__(self):
        self.rows = []
        self.tokens = self.invalid = 0

    def __call__(self, seat, system, prompt):
        if seat not in lead.MODELS or len(self.rows) >= MAX_CALLS or self.tokens + 4096 > MAX_TOKENS:
            raise RuntimeError("local trial budget reached")
        ready()
        body = dict(model=seat, stream=False, think=False, keep_alive="45s",
                    messages=[dict(role="system", content=system), dict(role="user", content=prompt)],
                    options=dict(temperature=0, num_ctx=4096, num_predict=240))
        start = time.monotonic()
        data = lead.request("chat", body)
        before, after = data["prompt_eval_count"], data["eval_count"]
        if any(type(n) is not int or n <= 0 for n in (before, after)):
            raise RuntimeError("missing model usage")
        self.tokens += before + after
        text = data["message"]["content"] if data.get("done_reason") == "stop" else ""
        valid = council.verdict(text)[0] is not None
        self.rows.append(dict(model=seat, valid=valid, tokens=before+after, ms=round((time.monotonic()-start)*1000, 2),
                              load_ms=round(data["load_duration"]/1e6, 2)))
        self.invalid = 0 if valid else self.invalid + 1
        if self.invalid >= 3:
            raise RuntimeError("three invalid replies in succession")
        return text


def run(emit, cases=CASES):
    if lead.resident():
        raise RuntimeError("server already in use")
    installed = {r["name"]: r["digest"] for r in lead.request("tags")["models"]}
    if any(not installed.get(m, "").startswith(digest) for m, digest in lead.MODELS.items()):
        raise RuntimeError("pinned local weights unavailable")
    ask = Ask()
    for i, model in enumerate(lead.MODELS):
        ready(sum(lead.NEEDED[i:]))
        ask(model, council.RULE, '{"point":"plan","proposal":{"request":"Add 1 to x","plan":"Return x+1"}}')
        if len(lead.resident()) != i+1:
            raise RuntimeError("could not retain both models on device")
        emit(dict(warmup=ask.rows[-1]))
    for item in pairs(cases):
        if lead.resident() != set(lead.MODELS):
            raise RuntimeError("residency changed")
        start = len(ask.rows)
        sample = measure(item, ask)
        emit(dict(sample=sample, usage=ask.rows[start:]))
    emit(dict(complete=True, tokens=ask.tokens, capacity=lead.capacity()))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--held", action="store_true", help="use the separate follow-up cases")
    args = parser.parse_args(argv)
    cases = HELD if args.held else CASES

    def emit(row):
        print(json.dumps(row, sort_keys=True), flush=True)

    emit(dict(cases=len(cases)*2, held=args.held, models=lead.MODELS, max_tokens=MAX_TOKENS, max_calls=MAX_CALLS))
    if args.execute:
        run(emit, cases)


if __name__ == "__main__":
    main()
