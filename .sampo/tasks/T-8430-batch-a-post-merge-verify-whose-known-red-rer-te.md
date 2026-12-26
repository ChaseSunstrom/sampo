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
batch: [T-7586, T-7719, T-7728, T-7729, T-7905, T-8255, T-8257]
inferred_deps: [T-6626, T-6660, T-7909]
---
# Batch: A post-merge verify whose known-red rer…; test_close_fields_trailer ContractAsksF…; Baseline red on trunk 043ee0…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7719 and T-7728: ContractAsksForTrailers is green on trunk, and the fm-builder contract names its lease-drop line — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers`
- [ ] T-7729, T-8257: BuilderChores, BriefOversizeRefused and LaneRecovery pass on the lane head or are recorded as red on the base commit with the name — verify with `python3 plugin/tests/run.py test_lanes -k BuilderChores -k BriefOversize -k LaneRecovery`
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
