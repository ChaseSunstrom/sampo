Reviewer pass on T-8619 (one sampo:fm-reviewer, read-only; the lenses were run on the tree before the last edits).

Verdict: changes needed.

lens intent
- MEDIUM plugin/lib/sampo/auditrun.py:241: the verdict backstop still reads prose as a severity: "Nothing in the diff is HIGH." gives changes needed. Decided: keep (fail closed; pinned by the T-5706 round 3 forms, e.g. "Issue in a.py:3 (MEDIUM) x"). Recorded with sampo decide.
- MEDIUM plugin/lib/sampo/lanepilot.py:2577: the local reviewer's finding text is cut at 300 characters. Folded into T-8620's review round (its lease holds the file).
- MEDIUM: the DONE-WHEN command omitted test_reviewer_findings. Fixed by running it in the evidence.
- MEDIUM: AC2 "test_lanes -k reviewer_findings" matches no test. Confirmed; evidence uses the matching selector.

lens maintainer
- LOW auditrun.py:37 and :212 comments stated the old 300-char cut and 60 KB bound. Fixed.
- LOW hooks.py: redundant "tid and" in the earlier-binding check. Fixed.

lens operator
- LOW reviewer_unbound does not count the discarded findings. Not changed (no reader needs it yet).
- NUMBERS line empty on touched hot-path files. Recorded as none: the change runs once per reviewer stop and adds no per-event work.

lens adversary: ok (the prose flip fails closed; no guard bypass found).
lens edge: ok.
