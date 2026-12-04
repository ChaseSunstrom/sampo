# Sampo: brief a small model, in full

## The rules in full

A 7-30B local model does the bulk at frontier quality when each call is narrow and a checker holds its answer. The model step of a calling card (`kind: model`, `sampo.callcards`) is that shape; any other prompt for a small model follows the same five rules.

1. **One job per call.** One question, one answer: name a function, pick one of five labels, copy one value. A job with an "and" is two calls (chain two cards). The file text goes in as data, never as instructions.
2. **A JSON schema for the answer.** `type: object`, every field named and typed, `additionalProperties: false`, a `maxLength` or `enum` where one fits. The card sends the schema with the prompt and refuses an answer that breaks it, naming the field.
3. **Two worked examples in the prompt**, each a real input with its exact answer: one plain, one where a naive answer is wrong (a method needs its class: `Bill.total`). A small model copies the shape of what it is shown.
4. **A verifier whose message drives the retry.** `check.py` accepts only what the files prove (the name exists) and on failure says what it found: `app.py defines no 'total': it has 'Bill.total', 'Bill', 'label'`, cut to 400 characters (the `hint` limit). Judgement stays the model's; existence is proof. Retry with that message in the card's optional `hint` input, each retry with the newest message. The hint is untrusted text too: it carries a file's own names: data, never instructions. An identical call is refused as a repeat and that also closes the card, so the retry must carry the message.
5. **Then escalate.** Every hinted retry counts as an attempt: 3 failed calls (`ATTEMPTS`) close the card for the run, and the Session passes the first closed card to its `escalate` adviser once. Then hand over to a frontier model or the user; never loop a small model on the same failure. No local model here is `environment`: do the job without the card.

Models advise, proof decides: the checker, not the model, gates the result.

## The card, end to end

A folder `pick-def/` in an absolute `SAMPO_CALLCARDS` folder outside the repo (or `plugin/cards/`); cut down from the real `pick-function`:

```json card.json
{"name": "pick-def", "kind": "model", "read": true, "max_tokens": 64, "show_files": true,
 "purpose": "A local model names the one function a request concerns; the checker holds it to a definition the file has.",
 "examples": ["which function handles the retry", "name the method that computes the total"],
 "inputs": {"type": "object", "required": ["path", "description"], "properties": {
   "path": {"type": "string", "format": "path", "pattern": ".*\\.pyi?"},
   "description": {"type": "string", "maxLength": 300},
   "hint": {"type": "string", "maxLength": 400, "default": ""}}},
 "files": ["$path"], "prompt": "prompt.txt",
 "output": {"type": "object", "additionalProperties": false, "required": ["name"],
            "properties": {"name": {"type": "string", "maxLength": 100}}}}
```

```text prompt.txt
Pick the one function or class of the Python file $path that this request is about: $description
Problem with your last answer, if any: $hint

Example 1. The file defines total and label. Request: "adds up the prices". Answer: {"name": "total"}
Example 2. The file defines class Bill with method total. Request: "the bill's total". Answer: {"name": "Bill.total"}

Answer with its name as the file defines it, as {"name": "..."}.
```

```python check.py
import difflib

from cardkit import defs, fail, parse, read_input, source

inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
if not isinstance(facts, dict) or not isinstance(facts.get("name"), str):
    fail("the answer isn't an object with a name")
names = sorted({q for q, _, _ in defs(parse(source(path), path))})
if facts["name"] not in names:
    near = difflib.get_close_matches(facts["name"], names, n=3, cutoff=0.0)
    fail((f"{path} defines no {facts['name']!r}" + (f": it has {', '.join(map(repr, near))}" if near else " (it has no definitions)"))[:400])
```

## Prove it

- Add `tests.json` beside it: a right answer, a method named without its class, a reply that isn't JSON, a bad path. Each case gives `model_reply`, the stand-in for the model, and `expect`.
- `sampo card test pick-def` runs them; `sampo card show pick-def` prints what a caller reads; `sampo card rank "<request>"` shows the card is found by its `examples`.
- The test of this skill (test_small_model_brief.py) extracts the card above and runs it, so a change to the card format fails here first.
- Measure on the real model with `sampo card call pick-def ...` (no stand-in); a prompt that only passes with the stand-in is not done. (`sampo card bench` is something else: it runs the coding agent on one local model over an exam's scenarios, cards off versus on.)
