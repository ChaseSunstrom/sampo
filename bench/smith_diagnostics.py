"""Measure failure-location recovery from synthetic logs. PYTHONPATH=plugin/lib python3 bench/smith_diagnostics.py
Optionally add --model NAME to run a loaded or installed model through loopback Ollama. No model output is executed.
"""
import argparse
import http.client
import json
import time

from sampo.cli import _smith_failure


CASES = (
    ("typescript", "web/cart.ts(103,14): error TS2304: Cannot find name 'subtotal'.", "web/cart.ts:103"),
    ("go", "--- FAIL: TestEmptyQueue (0.01s)\n    queue_test.go:85: got nil, want an empty queue", "queue_test.go:85"),
    ("rust", "error[E0425]: cannot find value `count` in this scope\n   --> src/view.rs:17:24", "src/view.rs:17"),
    ("clang", "native/buf.c:215:2: fatal error: 'header.h' file not found", "native/buf.c:215"),
    ("tsx", "\x1b[31mapp/Menu.tsx:67:11 - error TS2339: missing property\x1b[0m", "app/Menu.tsx:67"),
    ("node", "src/retry.js:29:6: error: Missing return statement", "src/retry.js:29"),
    ("pytest", "spec/test_items.py:23: in test_sku\nE   assert 2 == 1", "spec/test_items.py:23"),
    ("unittest", 'ERROR: test_min\n File "test_range.py", line 35, in test_min\nKeyError: min', "test_range.py:35"),
    ("short", "lib/io.cc:71:3: error: expected expression", "lib/io.cc:71"),
    ("absent", "Worker terminated without a traceback", "UNKNOWN"),
)


def ask(model, excerpt):
    """Read plain text from a local model. No tools, credentials or project data."""
    prompt = ("Identify the failing source or test location in this build log. Return only path:line "
              "(no column), or UNKNOWN if missing.\n\n" + excerpt)
    body = dict(model=model, messages=[dict(role="user", content=prompt)], think=False, stream=False,
                options=dict(temperature=0, seed=41, num_predict=64, num_ctx=2048))
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=90)
    try:
        conn.request("POST", "/api/chat", json.dumps(body), {"Content-Type": "application/json"})
        reply = conn.getresponse()
        if reply.status != 200:
            raise RuntimeError(f"Ollama returned HTTP {reply.status} for {model}")
        result = json.load(reply)
    finally:
        conn.close()
    return result["message"]["content"].strip(), result["prompt_eval_count"], result.get("load_duration", 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="Optional model already installed on loopback Ollama")
    args = parser.parse_args()
    rows = []
    for label, diagnostic, expected in CASES:
        progress = "".join(f"completed build step {i} of 31\n" for i in range(1, 32))
        log = diagnostic if label == "short" else f"Checking targets\n{diagnostic}\n{progress}Check failed"
        tail = "\n".join(log.rstrip().splitlines()[-20:])
        excerpt = _smith_failure(log, tail)
        row = dict(case=label, chars=len(excerpt))
        if args.model:
            start = time.monotonic_ns()
            answer, tokens, load = ask(args.model, excerpt)
            row.update(correct=answer == expected, prompt_tokens=tokens, elapsed_ms=round((time.monotonic_ns() - start) / 1e6),
                       load_ms=round(load / 1e6))
        else:
            row["excerpt"] = excerpt
        rows.append(row)
    print(json.dumps(dict(model=args.model, rows=rows), indent=2))


if __name__ == "__main__":
    main()
