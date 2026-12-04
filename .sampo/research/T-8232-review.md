**Verdict:** changes needed. Two of the three findings are verified by reading the code, not by running it (no shell here). The earlier ReDoS lead is dismissed: the tip at lanes.py:4755 is one flat class with no nested quantifier.

## lens: intent: changes needed
- HIGH — plugin/lib/sampo/lanes.py:4806-4810 — "Verdict: changes requested" is not in the changes vocabulary (_CHANGES_WORDS has "changes required", "needs changes", "request(s) changes", "not approved"; _CHANGES_LINE only matches the bare phrase), so a changes-requested report still records its clean lenses, the T-8214 failure. Fix: add `changes?\s+requested` to _CHANGES_WORDS, _CHANGES_LINE and _VERDICT_CHANGES (lanes.py:4759), with a test. — confidence PLAUSIBLE (read, not run) — siblings: lanes.py:4759, lanes.py:4803, lanes.py:4809-4810

## lens: adversary: changes needed
- HIGH — plugin/lib/sampo/lanes.py:4820 and 4755 — "_Verdict_: changes needed" (underscore emphasis) evades the gate: `\bverdict\b` cannot match inside "_Verdict_" because `_` is a word character, the prefix class at 4755 does not consume `_`, and _report_lines (4095) strips only backticks and `**`. So reviewer_lenses returns {"edge": 0} for "_Verdict_: changes needed\n\n## lens: edge\nNo findings.\n". Fix: strip `_` emphasis in the normaliser at 4095, 4781 and 4819, or treat `_` like `*` in 4755. — confidence PLAUSIBLE (traced, not run) — siblings: lanes.py:4095, lanes.py:4781, lanes.py:4819-4820

## lens: edge: changes needed
- MEDIUM — plugin/lib/sampo/lanes.py:4073 (predicate used at 4855 and 4911) — a bullet that opens with a severity word but is a count or prose is treated as an unparsed finding: "- HIGH: 0 issues", "- Low-level read of x.py", "- High-risk paths were not run" all match _STRAY, so a clean lens with them is refused and review_audits reports "changes needed: unparsed finding …" (lanes.py:4873). The sibling parser treats "- HIGH: 0 issues" as a zero count (tests/test_audit_run.py:206), and this is the past edge finding returning. Fix: exempt count shapes (SEV followed by none, 0, zero or no findings to end of line) and require a separator or location after the bullet severity; add a FromReview test. — confidence HIGH on the predicate (read, not run) — siblings: lanes.py:4855, lanes.py:4911; none other found (grepped `_STRAY`)

## lens: performance: ok
No finding. Per subagent message, hooks.py:10765, 10807 and 10869 now run a few regex matches per line, bounded by REVIEW_MAX (262144 bytes). There is no subprocess and no scan that grows with the ledger. The brief has no NUMBERS line, so this is reasoned, not measured, and makes no "faster" claim.

## Acceptance criteria
- `python3 plugin/tests/run.py test_audit -k FromReview`: not verifiable (no shell).
- "- MEDIUM file:line: text" counts as a finding via _FINDING_COLON (lanes.py:4065): met by reading.
- "Verdict: changes needed" with no parsed finding records no lens: met for the plain shape (lanes.py:4837, 4932-4935). Spellings in the findings above evade it.

## Implicit decisions
- A changes verdict anywhere in the report, including a fenced quote, blocks every lens.
- Severity-first prose bullets count as unparsed findings.
- "changes requested" and `_Verdict_` are not verdict words.

## Not checked
The test run; the full diff; the checklists file; any measured numbers.

**Noticed:** the lanes.py review path and the auditrun.parse sibling disagree on count lines; one shared severity-line predicate would stop the drift. No test covers count lines on the lanes path.
