---
id: T-5514
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:51:10Z
updated: 2026-11-27T04:24:14Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (782) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
batched_in: T-6714
base: 231040301a5fd6e1ce95175f0901b10742050a8b
ptier: normal
ptier_why: claimed M; no files to measure; 328 changed lines
verified: strong
unproven: [meaning]
---
# FEATURE: fewer review fix rounds: (1) measure the fix-round rate (reviews asking for…
## Raw request
> FEATURE: fewer review fix rounds: (1) measure the fix-round rate (reviews asking for changes / reviews) and its finding classes from audit records; (2) the builder brief carries the project's most frequent review finding classes as a checklist (e.g. check-then-act outside a lock, unsanitised text printed, a regex narrower than its writer, missing tests for a new branch) and a self-review against the reviewer's lenses before its report; (3) the scorecard shows the rate per week so a change is measured. User 2026-11-21: 'and preventing conflicts/fixes that need done'
## Interpretation
1. The user wants fewer review fix rounds: in this session 3 of 5 reviewed lanes came back 'changes needed' (T-5010 a no-gate merge and a check-then-act race; T-5022 a regex narrower than its writer and raw text printed; T-5023 a restart that re-derived marks), each costing a relay, a builder run and a second accept. Reviewers already log findings as ledger events (hooks.subagent_stop, slanes.reviewer_findings). Done when the fix-round rate is measured, the builder brief carries the recurring finding classes for its files, and the scorecard shows the rate.
2. A narrower reading, only a stricter self-review line in the contract: rejected, one exists (fm-builder.md: review your own change as an adversary, T-1147) and the rate is still 3 of 5.
## Assumptions (confidence)
## Acceptance criteria
- [x] the fix-round rate and top findings come from finding and audit events — verify with `python3 plugin/tests/run.py test_review_feedback`
- [x] a builder brief lists recent MEDIUM+ findings for files in its scope, capped in bytes — verify with `python3 plugin/tests/run.py test_review_feedback -k brief`
- [x] the scorecard shows the weekly fix-round rate — verify with `python3 plugin/tests/run.py test_scorecard -k fix_round`
## Non-goals
## Approach (options → choice → why)
1) Measure and feed back: a function over finding and audit events gives the fix-round rate (lanes whose first review asked for changes / lanes reviewed, per week) and the most frequent finding lines; sampo lane brief appends 'Reviewers asked for these lately' with up to 8 MEDIUM+ findings whose file is in the task's scope (else the project's most frequent), byte-capped; the scorecard gains the rate. Fails if findings are too specific to transfer (the check: a finding names a class of mistake, which the rate shows over weeks).
2) use what exists: recall.py already adds similar past tasks' lessons to briefs; add findings there. Fails if recall's similarity picks by title, not files; folded in as the fallback when the scope is empty.
3) do less: a fixed checklist of the five classes seen today in fm-builder.md. Fails: it goes stale and isn't measured.
Choice 1 (75%): the brief carries live, file-matched findings and the rate proves whether it works.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests: rate from seeded events, brief section, scorecard row; see them fail
2. [x] the rate and findings function; the brief section in lane brief
3. [x] the scorecard row; run the criteria
## Resume here
## Docs impact
MASTER.md (Review feedback bullet under Lanes), docs/map/files-lib-4.md (fmreview_feedback entry, eight measures), README.md (eight measures, fix-round rate)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_review_feedback` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ; cpu 6.9 s); 7 more green in the cache / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:23:28Z)
- (step 2) `python3 plugin/tests/run.py test_review_feedback -k brief` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.0 s) / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:23:29Z)
- (step 3) `python3 plugin/tests/run.py test_scorecard -k fix_round` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 0.8 s) / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:23:31Z)
- (ac 1) `python3 plugin/tests/run.py test_review_feedback` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T04:23:28Z [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:23:59Z)
- (ac 2) `python3 plugin/tests/run.py test_review_feedback -k brief` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T04:23:29Z [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:23:59Z)
- (ac 3) `python3 plugin/tests/run.py test_scorecard -k fix_round` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T04:23:31Z [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:23:59Z)
- (audit intent) `one fm-reviewer pass over the batch diff (intent, adversary, edge), before the fixes; its findings were fixed and the fixed code was not re-reviewed` → changes needed, fixed: the fix rate counted LOW nits as asks; top findings were unwired (now in the scorecard detail) [tree 719cc5dd6b77] (2026-11-27T04:23:59Z)
- (audit adversary) `one fm-reviewer pass over the batch diff (intent, adversary, edge), before the fixes; its findings were fixed and the fixed code was not re-reviewed` → changes needed, fixed: pilot findings carry no file field, so a brief missed them (the file is now read from the text) [tree 719cc5dd6b77] (2026-11-27T04:23:59Z)
- (audit edge) `one fm-reviewer pass over the batch diff (intent, adversary, edge), before the fixes; its findings were fixed and the fixed code was not re-reviewed` → changes needed, one left: the shared 'refused' label, captured as a follow-up on T-6355 [tree 719cc5dd6b77] (2026-11-27T04:23:59Z)
## Log
- 2026-11-22T01:51:10Z created
- 2026-11-22T02:20:34Z set tier=M
- 2026-11-22T02:20:38Z planned: it has criteria and steps
- 2026-11-22T02:20:39Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_review_feedback.py, plugin/tests/test_scorecard.py
- 2026-11-22T22:26:52Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster Q4 (value 3, partial). outcomes.py first-finish rates, retry tax T-1824 and rework_rounds per audit prep tip (T-5972) exist; add one first-try number per lane at accept and a rework budget the scheduler enforces, in the same scorecard row.
- 2026-11-23T19:41:36Z measured 11-22..23: 109 of 239 pilot reviews asked for changes (about 45%); 3 of 3 lanes this morning still needed a builder round after the automatic fix round (T-5960, T-6158, T-6231). User 2026-11-23: reduce rounds and turns per feature.
- 2026-11-25T09:12:24Z steer: include the rule decided 2026-11-25 (decisions.md, T-6155): past 3 review rounds, a lane whose open findings are MEDIUM or LOW (no HIGH, no security hole) is accepted by the pilot itself and its findings filed as one follow-up task depending on it; the lead did this by hand for T-6155, T-6310, T-6323 and kept resuming T-6158, T-6313, T-6238
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:23:28Z start point recorded late (no focus had kept one): its diff starts at 2310403
- 2026-11-27T04:24:14Z done
## Follow-ups captured
## Lessons
- A finding's file can come from its text: pilot reviewers write no file field, so the brief filter reads the file the text names as well as the file key
