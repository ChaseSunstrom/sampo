---
id: T-8898
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:21Z
updated: 2026-12-03T06:14:39Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# A red from a known-flaky class retries before a lane parks
## Raw request
> FEATURE: A red from a known-flaky class retries before a lane parks
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Flaky classes and rerun caps exist at train.py:40 and :503-515, but the park path (lanes.py resume_cause at :1988) does not read them, so a flaky red parks a lane for hours. @plugin/lib/sampo/lanes.py
> DONE-WHEN: a lane whose only red class is on the flaky list reruns it once and parks only if it stays red :: python3 plugin/tests/run.py test_lanes -k park_flaky_retry
## Interpretation
Reading 1 (chosen): the lane gate in lanes._verify (lane precheck, lane merge, record_at_return: the first red criterion refuses and the lane parks for hours) reruns a criterion once when every failing test it names is in the flake ledger (flakes.json, read as cli._known_flaky does), and refuses only if it stays red. The train (train.py _probe, CUT_RERUNS, FLAKY_ROUNDS) already reruns reds once, so the gap is the pre-train lane gate. Reading 2 (ruled out): change resume_cause (lanes.py:2009) to read the flaky list, because that function only decides when a parked lane is taken back and parks nothing; the red is raised earlier, in _verify.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a criterion whose only failing tests are on the flake ledger reruns once in the lane gate and passes when the rerun is green, while a red naming an unlisted test, or a known flake that stays red, still raises CriterionRed — verify with `python3 plugin/tests/run.py test_lanes -k park_flaky_retry`
## Non-goals
## Approach (options → choice → why)
Option 1: in lanes._verify, after a red `code`, when p is given and c.failing_tests(out) is non-empty and all in the known-flaky set, rerun the same command once; green means pass (recorded, noted on stderr), red raises CriterionRed as today. likely outcome: precheck, merge and return gates stop parking on known flakes, one extra run only for a ledger-known red. Option 2: use-what-exists: reuse train._probe's retry for the lane gate. likely outcome: train.py imports lanes, so it would be a circular import and it reruns only inside a train, leaving the precheck park. Option 3: do-less: only log the flaky class on the park. fails if: the lane still parks for hours, which is the complaint. Option 4: move _known_flaky into core and rerun any red once, ledger or not. fails if: it doubles the cost of every real red and hides nothing new. Choice 1 (80%): smallest change at the point that parks, keeps the cost to ledger-known reds, and a read-only helper shared via core avoids a cli import in lanes.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add class ParkFlakyRetry in plugin/tests/test_lanes.py modelled on VerifyTimeout (mock c.run_command, a flakes.json with one flaky test id in a tmp project dir, p given): tests test_park_flaky_retry_known_flake_green_on_rerun_passes, test_park_flaky_retry_still_red_raises, test_park_flaky_retry_unknown_test_raises_without_rerun (run_command called once), test_park_flaky_retry_no_p_is_unchanged; confirm red  <- CURRENT
2. [ ] Add known_flaky(p) to plugin/lib/sampo/core.py (the body of cli._known_flaky) and make cli._known_flaky return it, so lanes needs no cli import
3. [ ] In lanes._verify (around the `if code:` branch), when p is not None and only is None and failing tests are all in c.known_flaky(p), run the criterion once more; green falls through as a pass with a stderr note naming the flaky tests, red raises CriterionRed as before; keep timeouts and the unlisted-test path unchanged
4. [ ] Run the criterion plus python3 plugin/tests/run.py test_lanes -k VerifyTimeout, and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k park_flaky_retry` → ✗ exit 1 · run.py: no test matches test_lanes with -k park_flaky_retry [ran] [world c30dcdb9a4] (2026-12-03T06:14:39Z)
## Log
- 2026-11-30T16:44:21Z created
## Follow-ups captured
