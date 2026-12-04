---
id: T-8430
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_serve.py]
depends_on: []
source: followup
created: 2026-11-29T23:28:05Z
updated: 2026-12-03T05:09:51Z
asked: derived
batch: [T-7586, T-7719, T-7728, T-7729, T-7905, T-8142, T-8255, T-8257]
inferred_deps: [T-5862, T-6626, T-6660, T-6831, T-7909]
inferred_why: T-5862: named in its request; T-6626: named in its request; T-6660: named in its request; T-6831: named in its request; T-7909: named in its request
---
# Batch: A post-merge verify whose known-red rer…; test_close_fields_trailer ContractAsksF…; Baseline red on trunk 043ee0…
## Raw request
> T-7586: a post-merge verify whose known-red rerun fails holds sha pending with no full run and no clearing path until trunk's reds go green; tell trunk's red from sha's (or run the rerun on trunk's tree) so a fix on trunk can clear the hold (from T-6831 audit edge, lanes.py:9579)
> (a follow-up captured on T-6831)
> T-7719: test_close_fields_trailer ContractAsksForTrailers is red on trunk (baseline red)
> T-7728: Baseline red on trunk 043ee04a91: test_close_fields_trailer.ContractAsksForTrailers expects '`sampo lease drop` when' in the fm-builder contract text, which no longer says it
> T-7729: Baseline red on trunk 043ee04a91: test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict fails
> T-7905: sampo lane precheck's repo-shape run keeps no output and reruns no base-red class: T-7801 was refused 4 times on test_docs.Site (a class its diff can't reach) with nothing saying which test failed or whether trunk's own archived tree is red too; save the run's output beside the refusal and rerun red classes on trunk's tree first, as the land does (base rerun green)
> (a follow-up captured on T-7801)
> T-8142: False andons: 6 lanes (T-5862, T-6626, T-6660, T-6925, T-6305's agent lane, agent-ae95761769cfd28bf) and 6 scratch trees carry trunk's old tracked ANDON.md (bf346ba6a's blob) from their base, so sampo next and lane list show an andon for each until they merge trunk. core.andons could skip a note whose bytes equal a blob trunk once tracked, or a lane's recover could merge trunk first
> (a follow-up captured on T-5862)
> T-8255: test_suite_hygiene flags DraftedCloseLines (test_close_fields_trailer.py:303) and StuckRevert (test_recover.py:763) as inherited-test reruns; test_serve.StartInLane.test_a_gate_refusal_comes_back_as_refused_with_its_reason gets an empty refusal reason. Both red on main at 5512f1aacd (red before T-5900; found while closing it)
> (a follow-up captured on T-7909)
> T-8257: test_lanes BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file and LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone are red on base lanes.py (found by T-7909; not caused by its recover change)
> (a follow-up captured on T-7909)
## Interpretation
Eight red-on-trunk and hold defects, all reproducible from the trunk or lane state. (a) T-7719 and T-7728 are one: test_close_fields_trailer ContractAsksForTrailers is red on trunk 043ee04a91, because it expects the text '`sampo lease drop` when' in the fm-builder contract, which the contract no longer says. (b) T-7729 and T-8257's BriefOversize and LaneRecovery reds are on base lanes.py, not caused by any one change; T-7729 is test_lanes.BuilderChores' later-old-text conflict. (c) T-7586: a post-merge verify whose known-red rerun fails holds the sha pending with no path to clear it, even after trunk's reds go green (lanes.py:9579). (d) T-7905: sampo lane precheck keeps no output and reruns no base-red class, so T-7801 was refused four times on test_docs.Site with no reason; the run's output must be saved beside the refusal and the red classes rerun on trunk's tree first. (e) T-8142: 6 lanes and 6 scratch trees carry trunk's old tracked ANDON.md from their base, so core.andons (core.py:9515) reports a false andon for each until they merge trunk; a note whose bytes equal a blob trunk now tracks must not count. (f) T-8255: test_suite_hygiene flags DraftedCloseLines (test_close_fields_trailer:303) and StuckRevert (test_recover:763) as inherited reruns, and test_serve StartInLane gets an empty refusal reason. Reading 1 (chosen): one batch, one gate run, one review; each member is a fix or a test in the module that owns it. Reading 2 (ruled out): split the trunk reds (a, b, f) from the hold and precheck fixes (c, d, e); ruled out because the hold clears only when the trunk reds are fixed, so one review must see both.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7719 and T-7728: ContractAsksForTrailers is green on trunk, and the fm-builder contract names its lease-drop line — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers`
- [ ] T-7729, T-8257: BuilderChores, BriefOversizeRefused and LaneRecovery pass on the lane head or are recorded as red on the base commit with the name — verify with `python3 plugin/tests/run.py test_lanes -k BuilderChores -k BriefOversize -k LaneRecovery`
- [ ] T-7586, T-8142 and T-7905: a sha held on a rerun that trunk's reds clear is released, a blob-equal andon is not reported, and a precheck refusal keeps its output and names the red class — verify with `python3 plugin/tests/run.py test_lanepilot -k PostMerge test_core -k Andon test_lanes -k Precheck`
- [ ] T-8255: DraftedCloseLines and StuckRevert are not flagged as inherited reruns, and StartInLane's refusal carries its reason — verify with `python3 plugin/tests/run.py test_suite_hygiene -k DraftedCloseLines -k StuckRevert test_serve -k StartInLane`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the known-red rerun the land already runs on trunk's tree (for d), core.andons' existing note scan (for e), and the existing refusal path (for f); fails if: a red class has no trunk tree to rerun against, then the class is named in the refusal with the sha it failed on. 2. one shared red-tracking registry for all trunk reds; likely outcome: a new state file that drifts from the land's own record. 3. do less: fix (a), (b) and (e) only and leave the hold and precheck for later; likely outcome: the sha hold stays pending with no clear path, and precheck refusals stay silent. Choice 1 (75%): each member is a local fix with its own test; the trunk reds are fixed where they are red.
## Risks and rollback
Rerunning red classes on trunk's tree in precheck (d) doubles the gate time for a refused lane; cap the rerun to the named classes. Skipping a blob-equal andon (e) must not hide a real andon written after trunk's copy. Changing the contract text (a) must keep the other contract checks green.
## Execution prompt
## Steps
1. [ ] T-7719/T-7728 red-first: the ContractAsksForTrailers case in plugin/tests/test_close_fields_trailer.py fails on the current contract text; fix the contract text the test expects or the text, whichever is the stated rule.  <- CURRENT
2. [ ] T-7729/T-8257 red-first: run BuilderChores, BriefOversize and LaneRecovery by name on the lane head and on base; fix plugin/lib/sampo/lanes.py only where a case is red on the lane head.
3. [ ] T-7586/T-7905 red-first: a PostMerge case in plugin/tests/test_lanepilot.py (a held sha released when trunk's reds clear) and a Precheck case in plugin/tests/test_lanes.py (output kept, red class rerun on trunk); fix plugin/lib/sampo/lanes.py near 9579 and the precheck run.
4. [ ] T-8142 red-first: an Andon case in plugin/tests/test_lanes.py where a note equal to trunk's tracked blob is skipped; fix plugin/lib/sampo/core.py andons (9515).
5. [ ] T-8255 red-first: the DraftedCloseLines and StuckRevert cases in plugin/tests/test_suite_hygiene.py and the StartInLane reason case in plugin/tests/test_serve.py; fix only what is red. Run each new case by -k per step; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:05Z created
- 2026-12-01T03:51:29Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_serve.py']
## Follow-ups captured
- [ ] FIX: test_serve.HeldStartWaits fails on trunk (484e4284ee, same 0 != 1 at test_serve.py:4044): after a pilot hold clears, the pool does not start the held task within 120 s; the run deadline also kills it at 75 s (f-538142e7 discovered)
- [ ] FEATURE: Unlanded work left in T-5911's lane after its merge: plugin/tests/test_close_fields_trailer.py (DraftedCloseLines: BARE_GAP text updated to cli._field_gaps's '<docs updated | none: why>' wording, plus two assertFalse cases for _lands_draft… (f-7c1b6265 discovered) — whole text: audits/T-8430.finding-7c1b6265.md
