---
id: T-5243
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_milestone_close.py]
depends_on: [T-5242, T-5010, T-4246]
source: user
created: 2026-11-19T06:12:56Z
updated: 2026-11-26T01:51:17Z
parent: T-4323
big_key: c2
big_sig: 635f010d
harness_plan: big
batched_in: T-6787
---
# A milestone closes once as one merge on the build branch
## Raw request
> Child c2 of T-4323 (The big tiers): A milestone closes once as one merge on the build branch
## Interpretation
T-4323's Design, the interfaces this child touches:
- relies on: T-4220 (done) the tiers from one constant: big.big_tiers, big.is_big in plugin/lib/sampo/big.py
- relies on: T-4222 (done) the integration branch and the wave: big.anchor, big.branch (big.py:649), big.unmet, big.task_run; a child lane is cut from big/PARENT (lanes.py:2734-2786); sampo next gives the wave (core.py:7802)
- note: the gap is the GIANT. T-5010 refuses to close a milestone (it lands on big/GIANT, which sampo big close does not do yet: its test_refuse_a_milestone_of_another_big_task); a GIANT cannot close once; and a GIANT wave tells to plan a milestone that is expanded or whose children are all in (big.py _hand_out and wave_line read it as ready once its own children close).
- note: the milestone wave bug, grounded: task_expand adds each child to its parent's depends_on (big.py _write_children, line 472), so in the GIANT's wave_state an expanded milestone waits on its own children through unmet, then reads as ready once they close, and wave_line (big.py:1022) and _hand_out say plan for every ready milestone
- note: lanes: every child edits plugin/lib/sampo/big.py, which the lanes of T-4246 (about 420 lines, the Children record that kids_of reads) and T-5010 (about 300 lines, task_close) rewrite, so each child waits on both landing (external deps); c3 also edits the fmbig line of MASTER.md, which T-5007 and T-5008 change too, so it waits on those as well. T-4246 and T-5010 overlap each other (sampo lane list): merge one first
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo big close on a milestone of a GIANT lands it as one merge on the build branch through the T-5010 stages, then fast-forwards big/GIANT to the build head, also on a re-run after the merge; a big/GIANT with commits of its own is named with sampo big sync as the way on and left as it was; a sibling milestone after it then counts it landed; a big task under a big ancestor that is not a GIANT is still refused — verify with `python3 plugin/tests/run.py test_big_milestone_close test_big_close`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] replace the refusal of a GIANT's milestone in task_close (through big.giant_of) with the top-level path plus the big/GIANT fast-forward (update-ref with the old tip; skipped when big/GIANT was never cut), on both the merge and the already-merged path  <- CURRENT
2. [ ] test the merge, the fast-forward, the refused move and its message, the sibling counted landed, a re-run after a crash between the merge and the move, and a second run changing nothing
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:56Z created
- 2026-11-19T06:19:34Z set depends_on=['T-5242', 'T-5010', 'T-4246']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
