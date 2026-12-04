Reviewer pass (sampo:fm-reviewer) on T-5033 at HEAD 001e466c1 (+ label fix 8547cd784). Verdict: approve with nits. No blockers. The reviewer did not run tests (read-only); the lane ran them: test_private_sink_inventory + test_private_terms green (13 tests).

Covered: the ratchet (242 vs 238) and the fmguard cache/index writers, which are not repo-bound; the commit-message detector.

Findings:
- LOW test_private_sink_inventory.py: release.py _push exemption label named the tag; fixed in 8547cd784 (it covers the merge commit; the tag is in tag()).
- MEDIUM test_private_sink_inventory.py: exemptions keyed by (file, function); a new repo write added to an exempt function passes. Captured as a FIX task (not fixed here).
- LOW lanes.py:8288, new.py:203, release.py:2151: commit-message detector ignores list/tuple argv, Starred args and annotated-tag -m. No leak today (fixed text or already-redacted msg). Captured as a FIX task.

Not covered by this pass: adversary, operator, design lenses.
