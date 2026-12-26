"""model-tags' checker: whatever the model says, a job is in purposes or avoid, never both, and each sampling number it gives
is a number the card's text really holds. Which jobs suit the model is the model's judgement; the numbers are proof."""
import re

from cardkit import fail, read_input, source

inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
if not isinstance(facts, dict):
    fail("the answer isn't an object")
both = sorted(set(facts.get("purposes") or ()) & set(facts.get("avoid") or ()))
if both:
    fail(f"{', '.join(map(repr, both))} is in both purposes and avoid: the card says one or the other")
for k in ("purposes", "avoid"):
    seen = facts.get(k) or []
    if len(set(seen)) != len(seen):
        fail(f"{k} names a job twice")
text = source(path)
for k, v in (facts.get("body") or {}).items():
    label = r"repet(?:ition)?[_ -]penalty|repeat[_ -]penalty" if k == "repeat_penalty" else k.replace("_", "[_ -]")
    pattern = rf"""\b(?:{label})\b[ "'\x60]*(?:=|:|of|is)?[ "'\x60]*([0-9]+(?:\.[0-9]+)?)(?![\w]|\.\d)"""
    if not any(float(x) == v for x in re.findall(pattern, text, re.I)):
        fail(f"body {k} is {v}, which {path} does not state for {k}")
