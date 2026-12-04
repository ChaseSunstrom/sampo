---
id: T-5244
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_giant_close.py, MASTER.md]
depends_on: [T-5243, T-5010, T-4246, T-5007, T-5008, T-5224]
source: user
created: 2026-11-19T06:12:56Z
updated: 2026-11-26T01:51:17Z
parent: T-4323
big_key: c3
big_sig: db3a1180
harness_plan: big
batched_in: T-6787
---
# A GIANT closes once with no merge of its own
## Raw request
> Child c3 of T-4323 (The big tiers): A GIANT closes once with no merge of its own
## Interpretation
T-4323's Design, the interfaces this child touches:
- relies on: T-4220 (done) the tiers from one constant: big.big_tiers, big.is_big in plugin/lib/sampo/big.py
- relies on: T-4222 (done) the integration branch and the wave: big.anchor, big.branch (big.py:649), big.unmet, big.task_run; a child lane is cut from big/PARENT (lanes.py:2734-2786); sampo next gives the wave (core.py:7802)
- note: the gap is the GIANT. T-5010 refuses to close a milestone (it lands on big/GIANT, which sampo big close does not do yet: its test_refuse_a_milestone_of_another_big_task); a GIANT cannot close once; and a GIANT wave tells to plan a milestone that is expanded or whose children are all in (big.py _hand_out and wave_line read it as ready once its own children close).
- note: the milestone wave bug, grounded: task_expand adds each child to its parent's depends_on (big.py _write_children, line 472), so in the GIANT's wave_state an expanded milestone waits on its own children through unmet, then reads as ready once they close, and wave_line (big.py:1022) and _hand_out say plan for every ready milestone
- note: lanes: every child edits plugin/lib/sampo/big.py, which the lanes of T-4246 (about 420 lines, the Children record that kids_of reads) and T-5010 (about 300 lines, task_close) rewrite, so each child waits on both landing (external deps); c3 also edits the fmbig line of MASTER.md, which T-5007 and T-5008 change too, so it waits on those as well. T-4246 and T-5010 overlap each other (sampo lane list): merge one first
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo big close on a GIANT refuses while a milestone is open or its merge is not on the build branch, runs its Integration criteria on the build head, makes no merge commit and runs no full gate, is not refused as moved there by hand when big/GIANT sits on the build branch, writes one big_close event, and a red criterion changes nothing — verify with `python3 plugin/tests/run.py test_big_giant_close test_big_close`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] add the GIANT path to task_close, before the already-merged check: no merge stage and no second full gate, a milestone counted in when its merge is on the build branch  <- CURRENT
2. [ ] test an open milestone, a milestone done but not merged, a red criterion, a green close with big/GIANT on the build head, and a second run
3. [ ] MASTER.md's fmbig line says a milestone of a GIANT lands on the build branch and a GIANT closes with no merge of its own
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:56Z created
- 2026-11-19T06:19:34Z set depends_on=['T-5243', 'T-5010', 'T-4246', 'T-5007', 'T-5008', 'T-5224']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
