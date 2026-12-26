# Live landing and verification

A landed commit can be in use while its verification is still pending. Check the post-merge record and the release proof before treating that commit as verified.

## Choose the front checks

* `sampo lane mode gated` selects the regular train, the default for an unset mode. `FOREMAN_FULL_GATE=1` also forces gating.
* `sampo lane mode live` selects live landing. Without the `front_checks` key in project metadata, the fast path keeps the self-change checks and defers the project suite.
* With that key present, the live train also tests interactions on the merged tree. An empty list requests those interactions alone. A list can name extra front commands. A green check must match the exact accepted lane tip to qualify for a narrower run. Unknown reach keeps the full selection. The train includes common tests and changes on trunk since the fork. An empty interaction set skips the suite invocation.

The train checks the hook on a candidate containing it, including both allow and deny cases. A failed smoke blocks publication. The running checkout records the smoked tip after the successful fast-forward in either mode. These changes leave existing project settings alone.

## Verification behind the landing

The verifier runs the full suite and checks omitted from the front, restoring the scratch tree between checks. It checks each stored command against current configuration. A timeout or changed configuration leaves work outstanding. A verified shared pass can cover other pending merges only when it covers their obligations.

A different background command leaves the original narrowed suite on the list of required checks. On a staged train, only the final merged commit gets a receipt for complete, configured front checks. Release can combine it with the full pass for that same commit, tree and environment while both are fresh. A skipped or narrowed suite, warning or extra unconfigured command adds no front credit. If the receipt is absent the release must still prove every required check.

For a new failure, recorded reach can identify a single candidate. The verifier checks that the same failure occurs there and passes on its parent. Missing, incorrect or ambiguous reach keeps the usual search. An attributable red merge stays on trunk and gets an urgent fix. Only a person takes one back (`sampo lane verify --revert SHA`). An inherited failure needs separate investigation. A partial, flaky or stale result cannot stand in for all the configured checks at release.

## Hook load order

1. Load the working copy.
2. If import fails, try one pinned HEAD from Sampo's own checkout, including for lazy imports.
3. For a native PreToolUse import only, a syntax-damaged source may be recovered from the immediately preceding smoked parent. The branch-local installation needs both the local ref `refs/sampo/green/hook` and the private `sampo-hook-tested` receipt in its Git directory. The ref is shared with linked checkouts. The receipt is bound to one checkout. Only one library file may have changed under the plugin, by truncation or appending. There is no general fallback to an older policy.
4. If recovery fails, guarded tools and task completion are refused. A running handler is never replayed against the smoke marker. TaskCompleted cannot obtain evidence from that marker.

`sampo doctor` reports an active fallback and the revision used. Fix the working copy and verify the corrected tree. Smoke evidence alone grants no release or completion credit.

Run `python3 plugin/tests/run.py test_live_at_once test_train_live test_hook_green_fallback test_pm_trace_reach test_pm_behind_checks test_behind_gate_coverage test_ship_behind_pass` in a test checkout to exercise the boundaries.
