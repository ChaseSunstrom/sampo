---
id: T-8616
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-04T00:56:05Z
asked: verbatim
inferred_deps: [T-8277, T-8497]
inferred_why: T-8277: named in its request; T-8497: named in its request
builder: 2026-12-04T00:56:05Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Plan gate and dissent: refusals name the fix, and dissent is weighed instead of…
## Raw request
> FIX: Plan gate and dissent: refusals name the fix, and dissent is weighed instead of auto-rejected on the clock
>   plan_gate_refused 303 and "isn't planned enough" 84 (cli.py:5764-5777, lanes.py:3574; top gap "Interpretation: 2+ readings"); plan_refused "no usable dissent" 35; dissent auto-rejected 370 times on 56 tasks (smith.py:10615, smith.py:10667: "planning had used its share of the clock").
>   Fix: the plan template pre-fills the gate's fields; a refusal names the missing field with a filled example; dissent is weighed briefly before the clock share runs out, never dropped unread.
>   Overlaps: T-4398 T-6936 T-7890 T-8277 T-8497.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a plan written from the template passes the gate first time, and no dissent is rejected unread :: python3 plugin/tests/run.py test_plan_gate test_dissent
## Interpretation
Reading 1 (chosen): three class fixes in the plan gate and the dissent path: (a) the refusal for an empty Interpretation or Approach (core._EMPTY_SHAPE, gap_line, plan_skeleton) shows a filled example that itself passes the gate, and the skeleton PLANS.json carries it in the TODO mark, so a plan written from it passes first time; (b) smith._waive_rival, which today answers every open rival line 'rejected: not weighed, planning had used its share of the clock', instead weighs each line briefly (second._overlap of the line against the plan's Interpretation, Approach, criteria and steps) and answers 'adopted: <where the plan shows it>' or 'rejected: <the words the plan lacks>', never 'not weighed'; (c) the ledger counts of plan_gate_refused and dissent auto-rejects are the measure. Reading 2 (ruled out): lengthen the planning clock share (PLAN_SHARE) so dissent is never reached late, because the clock is a cost cap the user set and the 370 rejects came from slow plans, not a short share; also ruled out: loosening the gate, because the gate's content is what makes plans good.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A refusal for an empty Interpretation or Approach includes a filled example whose text passes the same gate when set on the task — verify with `python3 plugin/tests/run.py test_plan_gate_example`
- [ ] A skeleton PLANS.json filled by replacing each TODO mark with the example text it carries, then sampo task plan --file, leaves no content gap (a plan from the template passes the gate first time) — verify with `python3 plugin/tests/run.py test_plan_gate_example`
- [ ] Past the planning share, _waive_rival answers each open rival line adopted or rejected with a reason drawn from the plan's own words, never 'not weighed', and a line the plan covers is adopted — verify with `python3 plugin/tests/run.py test_dissent_weighed test_plan_clock`
- [ ] plan_gate_refused (303) and isn't planned enough (84) refusals, at focus and at lane brief, each name the missing field with a filled example, and the ledger event keeps the field kinds — verify with `python3 plugin/tests/run.py test_plan_gate_example`
- [ ] the top gap 'Interpretation: 2+ readings' is shown with a filled example of the chosen/ruled-out form, so a plan that follows it is not refused for it — verify with `python3 plugin/tests/run.py test_plan_gate_example`
- [ ] when the planner's reply to the rival lines holds no usable answer line (plan_refused 'no usable dissent'), each open line is weighed by weigh_dissent and answered, not left open for a refusal — verify with `python3 plugin/tests/run.py test_dissent_weighed`
## Non-goals
## Approach (options → choice → why)
Option 1: filled example in the refusal and in the skeleton TODO mark, plus a deterministic weigh in _waive_rival. likely outcome: a refused plan names its fix with text to copy, a late dissent is answered on its words in milliseconds, no new model call. Option 2: use-what-exists: only reword the existing refusal and keep the clock waive. likely outcome: fewer second-round refusals but dissent is still dropped unread, so half the task is missed. Option 3: do-less: raise PLAN_SHARE from 1/3 to 1/2. fails if: planning is slow for a reason the share does not touch, and dissent is still dropped unread when the longer share runs out. Option 4: one extra bounded model call per open rival line past the share. fails if: the call is the very clock cost the waive was written to avoid, and a local run with no child has nothing to ask. Choice 1 (85%): it is deterministic, free on the clock, works the same in the Claude Code plugin and in sampo code runs, and reuses second._overlap and plan_skeleton.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_plan_gate_example.py (refusal example text; skeleton fill passes the gate) and plugin/tests/test_dissent_weighed.py (covered line adopted, uncovered line rejected with named words, no 'not weighed'); confirm both red  <- CURRENT
2. [ ] In plugin/lib/sampo/core.py add a worked example to _EMPTY_SHAPE and to the skeleton TODO marks in plan_skeleton, built so the example itself satisfies Interpretation and Approach content gaps
3. [ ] In plugin/lib/sampo/second.py add weigh_dissent(b, text) over _overlap; in plugin/lib/sampo/smith.py make _waive_rival answer each line from it, with the where or the missing words in the reason; update the assertion in plugin/tests/test_plan_clock.py that expects a bare 'rejected:'
4. [ ] Run python3 plugin/tests/run.py test_plan_gate test_plan_gate_example test_dissent test_dissent_weighed test_plan_clock test_plan_gate_reads in the foreground and fix what fails
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-03T19:09:23Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-03T19:09:23Z)
- (ac 3) `python3 plugin/tests/run.py test_dissent_weighed test_plan_clock` → ✗ exit 1 · run.py: no test matches test_dissent_weighed [ran] [world c30dcdb9a4] (2026-12-03T19:09:23Z)
- (ac 4) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-03T19:09:23Z)
- (ac 5) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-03T19:09:23Z)
- (ac 6) `python3 plugin/tests/run.py test_dissent_weighed` → ✗ exit 1 · run.py: no test matches test_dissent_weighed [ran] [world c30dcdb9a4] (2026-12-03T19:09:23Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-04T00:55:46Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-04T00:55:46Z)
- (ac 3) `python3 plugin/tests/run.py test_dissent_weighed test_plan_clock` → ✗ exit 1 · run.py: no test matches test_dissent_weighed [ran] [world c30dcdb9a4] (2026-12-04T00:55:46Z)
- (ac 4) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-04T00:55:46Z)
- (ac 5) `python3 plugin/tests/run.py test_plan_gate_example` → ✗ exit 1 · run.py: no test matches test_plan_gate_example [ran] [world c30dcdb9a4] (2026-12-04T00:55:46Z)
- (ac 6) `python3 plugin/tests/run.py test_dissent_weighed` → ✗ exit 1 · run.py: no test matches test_dissent_weighed [ran] [world c30dcdb9a4] (2026-12-04T00:55:46Z)
## Log
- 2026-11-30T05:46:34Z created
- 2026-11-30T06:05:21Z data: 146 criteria edits and 53 back-stages after the lane started (mine 2026-11-30)
- 2026-12-04T00:56:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8616.builder.md
## Follow-ups captured
