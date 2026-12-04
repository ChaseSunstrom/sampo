Verdict: approve with nits. No HIGH findings.
lens intent — MEDIUM plugin/tests/test_pilotsig.py:319-328: checks the mode string and probe answer, no headless commit-in-lane test. Verified: true (no commit test in HeadlessEdit). Accepted: guard control test covers an in-lane write; a real claude -p bypass run is still pending the user's grant (see brief log).
lens adversary — MEDIUM plugin/lib/sampo/pilotsig.py:1004-1017: a hook timeout on a later call is fail-open under bypass. Verified: true, and the _permission_mode docstring accepts it (bounded by MAX_TURNS, MAX_USD, VERB_WALL_S). Captured as follow-up to bound it.
lens adversary — symlink escape cleared (fmguard.py:1699 judges realpath variants).
lens edge — ok (probe timeout or missing hook falls back to acceptEdits).
lens operator — LOW pilotsig.py:985: up to two serial probe hooks, each capped at 10 s, per headless start in a Claude folder. Verified: true. Accepted; captured with the follow-up for measuring it.
lens maintainer — LOW smith.py:415 and draft.py:86 still use acceptEdits. Verified: true. Out of this task's scope (step 3 names the pilot and run sessions); captured as follow-up.
