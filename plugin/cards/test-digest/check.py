"""Reconstruct every field from the actual log and the immutable files. Never launch a test here."""
import json

from cardkit import fail, read_input
from harness import analyze

request = read_input()
expected = analyze(request)
if json.dumps(request.get("facts"), sort_keys=True) != json.dumps(expected, sort_keys=True):
    fail("digest does not match the captured output and project source")
