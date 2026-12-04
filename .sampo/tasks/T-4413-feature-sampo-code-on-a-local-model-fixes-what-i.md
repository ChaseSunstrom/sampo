---
id: T-4413
type: FEATURE
tier: M
status: blocked
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T22:20:38Z
updated: 2026-11-27T04:13:54Z
inferred_deps: [T-4392]
inferred_why: T-4392: named in its request
batched_in: T-6714
---
# FEATURE: sampo code on a local model fixes what its function review kept one function at…
## Raw request
> FEATURE: sampo code on a local model fixes what its function review kept one function at a time, before the plan: for each kept claim (T-4388's review) the model writes one test for the claimed call in the repo's own test file (whole small file back, or skipped past a size cap), Sampo runs it and takes the claim only if it fails now; then the model returns the full new text of that one function, Sampo splices it, runs the new test and the suite, gives one retry with the failure, and puts function and test back if still red; each fix is recorded as red-then-green evidence and the planner is told what is fixed and proven and what was left unproven, so the plan covers only the rest. Why: on run s8-049 the local model fixed 7 of 24 planted bugs and holes in full runs, Sonnet 22, and 23 when given one flagged function at a time with the suite as guard (fix_probe.py, 19 s a repo, 34 calls), but 6 sound functions were rewritten too, which the failing-test-first step is there to stop. Before building: run the probe with and without the test-first step on a seed it has not seen and on scenarios minted from real repos (sampo exam gen --from-repo), count fixed defects and sound functions changed. Build as its own module beside funcreview with one call from smith._plan after _review_first; depends on T-4388 landing. Relates to T-4392.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T22:20:38Z created
- 2026-11-11T22:47:20Z integration answer (scout, 2026-11-11): sampo code has no detector of the project's test command (the model writes each criterion's verify); what exists is prove._suites(root, code) (plugin/lib/sampo/prove.py:101: the repo's gates from map._gates filtered to tests, then per-language scripts) and prove._pick (:203: the first suite that is green untouched). The fix loop uses those: pick the suite once per run, green before any change, and rerun it after each function is put in place.
- 2026-11-11T23:25:44Z unseen seed s31-055 (36 seeded functions): review flags 32/36 (bug 14/18, vuln 18/18), 9/72 sound flagged; fix direct 32/36 fixed, 5 sound functions changed and kept, 41 calls, 6 s a repo; fix test-first 28/36 (vuln 14/18), 0 sound kept changed, 6 sound changes not shown by a test, 77 calls, 39 s a repo. Reading: direct fixes more, test-first protects sound code; build = direct fix, then a change to a function the review did not flag with a promise must be shown by a test or is put back
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:13:54Z blocked: Not built in this run: a local-model fix loop for the function review's kept findings needs the local model's parity measured first (memory: locals stay off the lane critical path). Not started.
## Follow-ups captured
