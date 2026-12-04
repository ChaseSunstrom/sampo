---
id: T-5242
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_giant_wave.py]
depends_on: [T-4246, T-5010, T-5196]
source: user
created: 2026-11-19T06:12:55Z
updated: 2026-11-26T01:51:17Z
parent: T-4323
big_key: c1
big_sig: 50160fb3
harness_plan: big
batched_in: T-6787
---
# A GIANT wave names each milestone by what it needs next
## Raw request
> Child c1 of T-4323 (The big tiers): A GIANT wave names each milestone by what it needs next
## Interpretation
T-4323's Design, the interfaces this child touches:
- relies on: T-4220 (done) the tiers from one constant: big.big_tiers, big.is_big in plugin/lib/sampo/big.py
- relies on: T-4222 (done) the integration branch and the wave: big.anchor, big.branch (big.py:649), big.unmet, big.task_run; a child lane is cut from big/PARENT (lanes.py:2734-2786); sampo next gives the wave (core.py:7802)
- note: the gap is the GIANT. T-5010 refuses to close a milestone (it lands on big/GIANT, which sampo big close does not do yet: its test_refuse_a_milestone_of_another_big_task); a GIANT cannot close once; and a GIANT wave tells to plan a milestone that is expanded or whose children are all in (big.py _hand_out and wave_line read it as ready once its own children close).
- note: the milestone wave bug, grounded: task_expand adds each child to its parent's depends_on (big.py _write_children, line 472), so in the GIANT's wave_state an expanded milestone waits on its own children through unmet, then reads as ready once they close, and wave_line (big.py:1022) and _hand_out say plan for every ready milestone
- note: lanes: every child edits plugin/lib/sampo/big.py, which the lanes of T-4246 (about 420 lines, the Children record that kids_of reads) and T-5010 (about 300 lines, task_close) rewrite, so each child waits on both landing (external deps); c3 also edits the fmbig line of MASTER.md, which T-5007 and T-5008 change too, so it waits on those as well. T-4246 and T-5010 overlap each other (sampo lane list): merge one first
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a GIANT, sampo big run and the next line say plan for a milestone with no Children, its own wave for an expanded one with a child open (never waiting on its own children), and close for one whose children are all in — verify with `python3 plugin/tests/run.py test_big_giant_wave`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] add big.giant_of and big.milestone_need, and use them in wave_state (a milestone's own children are not counted as what it waits on), the GIANT branch of _hand_out and wave_line  <- CURRENT
2. [ ] test the three needs on a GIANT with three milestones, and that an XL or HUGE task wave is unchanged
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:55Z created
- 2026-11-19T06:19:33Z set depends_on=['T-4246', 'T-5010', 'T-5196']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
