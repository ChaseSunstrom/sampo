Verdict: changes needed. One HIGH: the close's NUMBERS line never gets the per-call figure that T-6525 asked for.

lens: intent
- HIGH plugin/lib/sampo/smith.py audits_needed_numbers (no production caller; only plugin/tests/test_smith_small.py). T-6525 asked for the figure in the close's NUMBERS line; the close line is unchanged. AC1 checks a returned string by regex.
- LOW smith.py audits_needed_numbers: the line is "NUMBERS: _audits_needed: X us per call ...", not the "<metric>: <before> -> <after>" shape lanes.py:4540 asks for.

lens: adversary: ok (no sink or untrusted input in the diff; louhi.py:3395 unlink is pre-existing, not in this diff)

lens: edge
- LOW smith.py audits_needed_numbers: calls=0 raised ZeroDivisionError; calls=-1 printed a negative figure.
- LOW measure.py regain (via lanes.py log_landed): a no-record pipeline task still takes the project lock; under a busy lock it raises and logs gain_failed. The new test_measure no-record test only passes with a free lock. Pre-existing T-5736 behaviour; the busy-lock test asserts it on purpose.

Acceptance criteria: T-6525 AC1 met in its test form only (the live close does not carry the figure); T-7074 AC2 met by test_measure (existing rewrite test plus the new no-record test).
