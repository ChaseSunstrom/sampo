---
id: T-6136
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_land_merged.py, plugin/tests/test_docs.py]
depends_on: []
source: followup
created: 2026-11-23T03:33:57Z
updated: 2026-12-02T16:41:15Z
asked: derived
batch: [T-6130, T-6133, T-6135]
harness_plan: drain
inferred_deps: [T-4913]
inferred_why: T-4913: named in its request
---
# Drain T-5093's follow-ups: T-4913 review (MEDIUM): Crite…; The land's end summary lists …; The local-review parity reco…
## Raw request
> T-6130: T-4913 review (MEDIUM): Criterion 3 and 1 verify with `test_show_it test_docs`, but the last green run that included test_docs was at tree f19ddbaa84ba; the final tree is 817ca1b50ca5 and only test_show_it was re-run on it. The skill and tests changed after (evidence line, extra tests; the listing note says +97 while the description is 96 chars). The listing total sits 8 chars under the new 2400 cap and the skill body is 56 of 60 allowed lines, so a late edit could break test_docs. Fix: Re-run `python3 plugin/tests/run.py test_show_it test_docs` on the final tree and record it as evidence before the close. (~/.claude/foreman/state/projects/foreman-4a056f/tasks/T-4913-feature-a-show-it-skill-from-the-user-s-2026-11.md:69)
> (a follow-up captured on T-5093)
> T-6133: the land's end summary lists lanes as parked that landed later in the same land (21:25:58: 'parked T-6090 / T-5707 / T-6048' after 'closed T-6090' at 21:14:38, 'closed T-6048' at 21:14:35, and T-5707's merge 81dca8842 on trunk), so watchers and the lead act on stale parks; the summary must list only a lane's final outcome in that land. DONE-WHEN: a stub land where a lane parks in train 1 and lands in train 2 summarises it as landed only :: python3 plugin/tests/run.py test_lane_train -k SummaryFinalOutcome
> (a follow-up captured on T-5093)
> T-6135: the local-review parity record scores local verdicts against Claude's as ground truth, which conflicts with the learning rule that models learn only from outcomes, the user's words and test verdicts; score parity against outcomes instead (a merged lane later reverted, a follow-up filed on its diff, a red verify) and keep Claude agreement as a secondary signal. DONE-WHEN: the parity record carries an outcome-based recall per lens and class :: python3 plugin/tests/run.py test_lanepilot -k ParityOutcomes
> (a follow-up captured on T-5093)
## Interpretation
Reading 1: do T-6130, T-6133, T-6135 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6136. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper. The host's criteria are every member's own plus the drain's check: a member is closed done only when the host is, so a member criterion not met keeps the host open (T-5717).
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6130: the skill's verify commands are re-run on the final tree and the listing count matches the description length — verify with `python3 plugin/tests/run.py test_docs`
- [ ] T-6133: the land's end summary lists a lane as parked only if its final outcome in that land is parked — verify with `python3 plugin/tests/run.py test_land_merged`
- [ ] T-6135: the local-review parity record scores local verdicts against outcomes first and Claude agreement second — verify with `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity`
## Non-goals
## Approach (options → choice → why)
1. Fix each member at its cause, with a failing test first. T-6130: re-run the skill's verify commands (test_docs, and the show-it check) on the final tree and fix the listing count note (+97 against 96 chars) and the listing total. T-6133: in the land's end summary (plugin/lib/sampo/train.py around line 7004, the parked lines built from got['parked']) keep only each lane's final outcome in this land, so a lane that landed later in the same land is not listed as parked; test in plugin/tests/test_land_merged.py with a stub land where a lane parks and then lands. T-6135: the parity record (plugin/lib/sampo/lanepilot.py parity_rows at line 718 and _log_parity at line 736) scores local verdicts against outcomes (a merged lane later reverted, a follow-up on its diff, a red verify) first, and keeps Claude agreement as a secondary signal; test in the LocalReviewParity class of plugin/tests/test_lanepilot.py at line 1812. Fails if: no outcome record exists for a class, so the score has no ground truth, which would leave the primary signal empty for new classes. 2. Reuse the final-outcome record that the land already writes for each lane, and the existing LocalReviewParity fixtures in test_lanepilot.py. Fails if: the outcome record is written after the summary, so the summary still reads stale data. 3. Do less: fix only T-6133 (the stale park line) and capture T-6130 and T-6135 as follow-ups. Fails if: the parity record keeps scoring against Claude as ground truth, which the learning rule forbids. Likely outcome: T-6133 is met and two members stay open. Choice 1 (65%): fix all three at their causes, because each is a small change in one function and the learning rule makes T-6135 a defect, not a preference.
## Risks and rollback
Touches train.py (the land summary text only), lanepilot.py (parity scoring, which decides when a local review is trusted), and the docs listing count. A parity change can shift which lanes use local review, so the LocalReviewParity tests run first. Rollback: revert the batch merge commit; each member is its own hunk.
## Execution prompt
## Steps
1. [ ] T-6133: write a failing stub-land test in plugin/tests/test_land_merged.py where a lane parks and then lands in the same land, then filter the parked lines in train.py around line 7004  <- CURRENT
2. [ ] T-6135: write a failing LocalReviewParity test in plugin/tests/test_lanepilot.py for the outcome-first score, then change lanepilot.py parity_rows and _log_parity
3. [ ] T-6130: re-run the verify commands on the final tree in plugin/tests/test_docs.py and fix the listing count note
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T03:33:57Z created
- 2026-12-01T03:25:18Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_land_merged.py', 'plugin/tests/test_docs.py']
## Follow-ups captured
- [ ] FEATURE: T-5308 follow-up: a final ship that pushed nothing leaves the publish grant on the brief with no expiry (train.py ~4362); end it with the land or record an expiry (f-041de52c discovered)
- [ ] CLEAN: judge_declines and _fix_env duplicate the child-env pop list; one shared helper (lanepilot.py ~2072 and ~1923) (f-b6d555f9 discovered)
