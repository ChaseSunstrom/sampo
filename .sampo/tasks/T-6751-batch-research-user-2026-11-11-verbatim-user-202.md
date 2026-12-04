---
id: T-6751
type: RESEARCH
tier: L
status: done
priority: normal
scope: [research/T-6751.md]
depends_on: []
source: user
created: 2026-11-26T01:50:58Z
updated: 2026-12-02T21:02:23Z
asked: derived
batch: [T-4438, T-4496, T-4509, T-5565, T-5567, T-5602, T-5719, T-5896]
inferred_deps: [T-5584]
inferred_why: T-5584: named in its request
rival_at: 2026-12-02T16:28:32Z
rival_split: true
planned_by: run-plan
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T17:24:54Z
plan0_at: 2026-12-02T16:57:52Z
plan0_scope: [research/T-6751.md]
builder_model: haiku
review_tree: d760f9bddabd
changes_asked: a3bbf1292a7d225fd
changes_asked_at: 2026-12-02T17:33:42Z
changes_asked_tree: 7b87c5bfc303
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [meaning, research-uncited]
builder_returned: 2026-12-02T17:39:34Z
returned_tip: 82c8e1e50b5eb3813e2e7c3b6165064f8b930b0e
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-10146
deferred_tree: d760f9bddabd
reviewed_tip: 813d42d1523f4d579d26091bd546c56378c46bef
accepted_tip: 813d42d1523f4d579d26091bd546c56378c46bef
accepted_at: 1796233551.9
lane_stop: merged 2026-12-02T21:02:10Z
---
# Batch: RESEARCH: (user 2026-11-11, verbatim) '…; User 2026-11-12: 'Are you also testing …; Ok, can you also read all st…
## Raw request
> T-4438: RESEARCH: (user 2026-11-11, verbatim) 'how can we super improve the performance/effeciency/cost so everything use it is not only 10x better, smarter, faster, but also cheaper, including you and big models, etc.' -- plan answered in chat: (1) route by measured need: plain first, harness only where it buys checks (Sonnet+Sampo cost 1.5-8x for the same result on the hard exam); (2) cascade local -> Sonnet -> bigger per step, tests decide escalation; (3) every solved problem becomes a card (0 -> 15/15 for 0.38 USD); (4) compute-the-evidence step for diagnosis/ideas; (5) test and land cost (T-4266): affected gates, leaked processes, flaky blame; (6) orchestration waits off the big model; one metric: cost per solved hidden check, gated at merge
> T-4496: user 2026-11-12: 'Are you also testing the local model writing the plan? etc.? and you can use the smaller local models on this machine along with the 27b one': measure every role split on the hard exam's six problems with today's code and the same 2x clock: (1) the 27B plans and works (the 21 was measured before the fixes), (2) the 27B plans and a smaller on-machine model works, (3) a smaller model alone, (4) Sonnet plans and a smaller model works; then use the small models beside the 27B inside one run (side jobs: summaries, the adversary lens, reads) where the numbers say they hold
> T-4509: ok, can you also read all steers and improve sampo from the Jarvis logs again?
> T-5565: How can we add a crap ton more cards, and ones for big models too like yourself, etc. That local models can also use, etc. In all possible areas, and actually have them be used
> T-5567: Also read all of your past tool calls and turns and all of the other sessions to, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unecessady context and waste turns, same with builders etc.
> T-5602: RESEARCH: Lead autocompact at 50% instead of 75% (CLAUDE_AUTOCOMPACT_PCT_OVERRIDE): a one-day A/B from session logs on tokens per closed task; the lead averages 184k context per call (estimated ~4M a day net). Measure offline only, no Claude benchmark runs (T-5584)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> T-5719: And how can we make it so you also dont need to call tools or really do anything and everything is automated, including all subagents, etc. And still incredibly fast, you can do brainstorms for these in all areas, etc.
> T-5896: You can use the local models for cards too, including Jarvis, also do a super recursive brainstorm on how we can improve the speed of everything, cost, token usage, and make everything more one shot so stuff doesn't need to keep going back and forth and taking for ever, and prevent shit from just breaking things and making stuff take hours instead of being quick, etc. And all things sampo does for improvements shouldn't just be specific to sampo but all repos and projects, and not just the ones I have, but every possible thing, etc.
## Interpretation
Reading 1: do T-4438, T-4496, T-4509, T-5565, T-5567, T-5602, T-5719, T-5896 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6751. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4438: research/T-6751.md has a T-4438 section with a measured number — verify with `grep -q '^## T-4438' research/T-6751.md`
- [x] T-4496: research/T-6751.md has a T-4496 section with a measured number — verify with `grep -q '^## T-4496' research/T-6751.md`
- [x] T-4509: research/T-6751.md has a T-4509 section with a measured number — verify with `grep -q '^## T-4509' research/T-6751.md`
- [x] T-5565: research/T-6751.md has a T-5565 section with a measured number — verify with `grep -q '^## T-5565' research/T-6751.md`
- [x] T-5567: research/T-6751.md has a T-5567 section with a measured number — verify with `grep -q '^## T-5567' research/T-6751.md`
- [x] T-5602: research/T-6751.md has a T-5602 section with the measured autocompact A/B on tokens per closed task — verify with `grep -q '^## T-5602' research/T-6751.md`
- [x] T-5719: research/T-6751.md has a T-5719 section with a measured number — verify with `grep -q '^## T-5719' research/T-6751.md`
- [x] T-5896: research/T-6751.md has a T-5896 section with a measured number — verify with `grep -q '^## T-5896' research/T-6751.md`
## Non-goals
## Approach (options → choice → why)
1. Reuse what exists: a research batch writes one section per member into research/T-6751.md, each with the numbers it measured from existing logs and the cached notes in ~/.cache/claude-ops (automation-lead.md, automation-sessions.md), with no Claude benchmark run (T-5584). Each criterion checks that its section exists. Fails if: a section is written from memory with no measured number, which the heading check does not catch, so each section must name its source file. 2. Do less: answer the measurable members (T-5602 autocompact A/B from logs, T-5567 automation sweep, T-4496 role split from existing exam logs, T-5565 card count) and mark the open brainstorm members accepted with a reason; likely outcome: the numbers that drive the next decision land, the brainstorm members wait. 3. Measured sections first in cost order: T-5602 and T-5567, then T-4496 and T-4438, then T-5565, T-5719, T-5896 and T-4509 last. Likely outcome: each measured section cites a number from an existing log; fails if: a log is too large to read within budget, which the heading check catches. Choice 3 (55%): cost numbers come first and each section is its own commit; option 2 is the fallback if the session logs are too large to read within budget.
## Risks and rollback
No Claude benchmark run may start (the no-fable-exam-arms rule), so every number must come from an existing log. The batch reads session logs that hold user content, so it writes counts only and quotes nothing. Rollback: revert the research commit.
## Execution prompt
## Steps
1. [x] T-4438: RESEARCH: (user 2026-11-11, verbatim) 'how can we super improve the…
2. [x] T-4496: User 2026-11-12: 'Are you also testing the local model writing the plan? etc.? and you…
3. [x] T-4509: Ok, can you also read all steers and improve sampo from the Jarvis logs again?
4. [x] T-5565: How can we add a crap ton more cards, and ones for big models too like yourself, etc.…
5. [x] T-5567: Also read all of your past tool calls and turns and all of the other sessions to, and…
6. [x] T-5602: Lead autocompact at 50% instead of 75% (CLAUDE_AUTOCOMPACT_PCT_OVERRIDE): a one-day A/B…
7. [x] T-5719: And how can we make it so you also dont need to call tools or really do anything and…
8. [x] T-5896: You can use the local models for cards too, including Jarvis, also do a super recursive…
## Resume here
<!-- auto -->
- 2026-12-02T17:34:18Z steps 8/8 done
- git: foreman/T-6751; 2 uncommitted: research/T-6751-ctxab.py, research/T-6751.md
- touched since last checkpoint: research/T-6751-ctxab.py, research/T-6751.md
## Docs impact
none: research deliverable only; no user-facing docs changed
## Verification evidence
- (step 1) `grep -q '^## T-4438' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:29:53Z)
- (step 2) `grep -q '^## T-4496' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:29:55Z)
- (step 3) `grep -q '^## T-4509' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:29:56Z)
- (step 4) `grep -q '^## T-5565' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:29:57Z)
- (step 5) `grep -q '^## T-5567' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:29:59Z)
- (step 6) `grep -q '^## T-5602' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:30:00Z)
- (step 7) `grep -q '^## T-5719' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:30:05Z)
- (step 8) `grep -q '^## T-5896' research/T-6751.md` → exit 0 · (no output) [ran] [tree 7b87c5bfc303] [world c30dcdb9a4] (2026-12-02T17:30:06Z)
- (step 1) `grep -q '^## T-4438' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:22Z)
- (step 2) `grep -q '^## T-4496' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:24Z)
- (step 3) `grep -q '^## T-4509' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:25Z)
- (step 4) `grep -q '^## T-5565' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:27Z)
- (step 5) `grep -q '^## T-5567' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:29Z)
- (step 6) `grep -q '^## T-5602' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:30Z)
- (step 7) `grep -q '^## T-5719' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:32Z)
- (step 8) `grep -q '^## T-5896' research/T-6751.md` → exit 0 · (no output) [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:36:34Z)
- (ac 1) `grep -q '^## T-4438' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:22Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 2) `grep -q '^## T-4496' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:24Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 3) `grep -q '^## T-4509' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:25Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 4) `grep -q '^## T-5565' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:27Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 5) `grep -q '^## T-5567' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:29Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 6) `grep -q '^## T-5602' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:30Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 7) `grep -q '^## T-5719' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:32Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 8) `grep -q '^## T-5896' research/T-6751.md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:36:34Z [ran] [tree ac9cd55c7cee] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (audit intent) `research/T-6751.md: 8 sections, each re-verified against its source file; 8 step evidences re-recorded (exit 0); reviewer findings a-f applied; replay script copied to research/T-6751-ctxab.py` → each batch member has its own measured section; uncomputed metrics named as not done [tree ac9cd55c7cee] (2026-12-02T17:37:30Z)
- (audit adversary) `research/T-6751.md: 8 sections, each re-verified against its source file; 8 step evidences re-recorded (exit 0); reviewer findings a-f applied; replay script copied to research/T-6751-ctxab.py` → the -18% is a window total with the 21-close denominator caveat; unsourced figures (cost pair, 12-scenario claim) removed [tree ac9cd55c7cee] (2026-12-02T17:37:30Z)
- (audit edge) `research/T-6751.md: 8 sections, each re-verified against its source file; 8 step evidences re-recorded (exit 0); reviewer findings a-f applied; replay script copied to research/T-6751-ctxab.py` → 457 vs 465 class sums and 412 vs 402+10 titles reported, not reconciled away [tree ac9cd55c7cee] (2026-12-02T17:37:30Z)
- (audit operator) `research/T-6751.md: 8 sections, each re-verified against its source file; 8 step evidences re-recorded (exit 0); reviewer findings a-f applied; replay script copied to research/T-6751-ctxab.py` → replay rerunnable with python3 -I research/T-6751-ctxab.py <transcript> [tree ac9cd55c7cee] (2026-12-02T17:37:30Z)
- (audit maintainer) `research/T-6751.md: 8 sections, each re-verified against its source file; 8 step evidences re-recorded (exit 0); reviewer findings a-f applied; replay script copied to research/T-6751-ctxab.py` → run labels and the cascade12l caveat stated; arm C and Sonnet arms listed as open [tree ac9cd55c7cee] (2026-12-02T17:37:30Z)
- (ac 1) `grep -q '^## T-4438' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 2) `grep -q '^## T-4496' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 3) `grep -q '^## T-4509' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 4) `grep -q '^## T-5565' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 5) `grep -q '^## T-5567' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 6) `grep -q '^## T-5602' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 7) `grep -q '^## T-5719' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (ac 8) `grep -q '^## T-5896' research/T-6751.md` → exit 0 · (no output) [ran] [tree c41d1dc12b1a650384cb46dc7ec0fa6ba6f94fa9] [world c30dcdb9a4] (2026-12-02T17:39:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c41d1dc12b1a] (2026-12-02T17:41:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c41d1dc12b1a] (2026-12-02T17:41:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c41d1dc12b1a] (2026-12-02T17:41:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c41d1dc12b1a] (2026-12-02T17:43:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c41d1dc12b1a] (2026-12-02T17:43:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c41d1dc12b1a] (2026-12-02T17:43:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d760f9bddabd] (2026-12-02T17:45:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d760f9bddabd] (2026-12-02T17:45:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d760f9bddabd] (2026-12-02T17:45:13Z)
- (audit intent) `fm audit run (findings deferred to T-10146)` → ok [tree d760f9bddabd] (2026-12-02T17:45:16Z)
- (audit maintainer) `fm audit run (findings deferred to T-10146)` → ok [tree d760f9bddabd] (2026-12-02T17:45:18Z)
- (ac 1) `grep -q '^## T-4438' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 2) `grep -q '^## T-4496' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 3) `grep -q '^## T-4509' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 4) `grep -q '^## T-5565' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 5) `grep -q '^## T-5567' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 6) `grep -q '^## T-5602' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 7) `grep -q '^## T-5719' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
- (ac 8) `grep -q '^## T-5896' research/T-6751.md` → exit 0 · (no output) [ran] [tree d760f9bddabd8c1fff1f2463d2b7694466c9250e] [world c30dcdb9a4] (2026-12-02T17:46:45Z)
## Log
- 2026-11-26T01:50:58Z created
- 2026-12-01T03:29:37Z set scope=['research/T-6751.md']
- 2026-12-02T16:57:38Z planning pass: wrote dissent from one model call
- 2026-12-02T16:57:49Z lane: ~/.claude/foreman.lanes/T-6751 on foreman/T-6751
- 2026-12-02T16:57:52Z focused
- 2026-12-02T16:59:20Z lane removed: ~/.claude/foreman.lanes/T-6751; ended 2 leftover processes: bash, python3
- 2026-12-02T17:24:54Z lane: ~/.claude/foreman.lanes/T-6751 on foreman/T-6751
- 2026-12-02T17:24:57Z focused
- 2026-12-02T17:33:56Z scope: research/T-6751-ctxab.py is the replay script the T-5602 numbers come from (reproducibility, reviewer maintainer lens)
- 2026-12-02T17:37:05Z scope: research/T-6751-ctxab.py is the replay script behind the T-5602 numbers, copied from ~/.cache/claude-ops/mine so the result is reproducible (no code path touched)
- 2026-12-02T17:37:54Z done
- 2026-12-02T17:38:14Z committed 40cf4aab99 (3 files)
- 2026-12-02T17:39:34Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T21:02:10Z merged foreman/T-6751 in merge train
- 2026-12-02T21:02:23Z lane removed: ~/.claude/foreman.lanes/T-6751
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- T-4438/T-4496/T-5602 is the load-bearing ask: change sampo’s model routing from fixed high-cost agents to a measured cascade — local 27B → smaller local → Sonnet → big model — and prove **cost per solved hidden check**, so `plugin/lib/sampo/lanes.py` and `plugin/tests/bench_hooks.py` gain routing/t…
- T-5565/T-5567/T-5719 means make solved work reusable: extend card creation/retrieval in `plugin/lib/sampo/train.py` and `plugin/lib/sampo/hooks.py` so cards replace repeated tool calls and raw context, with local models drafting/validating cards and big models consuming them.
- T-4509/T-5896 means mine Jarvis/session logs for systemic sampo improvements, not one repo: add log-derived rules or research artifacts in `.sampo/research/` that change default policies in `plugin/lib/sampo/core.py` or `plugin/lib/fmguard.py` across projects.
- A secondary but explicit reading is a narrow A/B for autocompact: set `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` at 50 vs 75 from session logs only, with no live Claude benchmark, affecting hook/env in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/cli.py` and tokens-per-closed-task metric in `plugin/test…
Approaches:
- **Measurement-first cascade:** instrument `plugin/tests/bench_hooks.py` and `plugin/lib/sampo/lanes.py` to run the hard exam’s six problems under the same 2x clock with local 27B, smaller local, Sonnet, and big model; store per-step tokens/model/cost, compute **cost per solved hidden check**, and g…
- **Card-first reuse:** after a hidden check passes, write a versioned card through `plugin/lib/sampo/train.py` into `.sampo/tasks/`; before a task, inject matching card via `plugin/lib/sampo/hooks.py` and use local models for summaries/adversary lens/reads so the main model gets precomputed evidence…
- **Context/hook-first:** set `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` to 50 in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/cli.py` for lead sessions, with an offline A/B from `~/.cache/claude-ops` logs in `.sampo/research/` comparing tokens per closed task without live Claude runs.
- **Cross-repo policy mining:** add a log-mining pass in `.sampo/research/` that turns Jarvis/session logs into patches for `plugin/lib/sampo/core.py`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/fmguard.py`, targeting leaked processes, flaky blame, affected gates, and unnecessary context, then gate…
Failure modes:
- Routing on noisy hidden checks makes local 27B look cheaper by missing regressions; `plugin/tests/bench_hooks.py` must run `--runs 20` and compare the hard exam’s six problems against the existing gate suite before accepting a cost win.
- Card retrieval in `plugin/lib/sampo/hooks.py` injects stale cards from old commits, causing builders to edit wrong code; cards need a `card_version` key tied to HEAD/test path and validation by `python3 -I plugin/lib/sampo/workflowlint.py` or `python3 plugin/tests/e2e/roundtrip.py` before injection.
- Autocompact at 50% can erase necessary state — diffs, failing tests, repo map — and force re-reading, raising tokens; the A/B must compare closed-task outcomes, not only input tokens, using `fm replay` or `plugin/tests/run.py` metrics.
- Over-automating in `plugin/lib/sampo/hooks.py`/`plugin/lib/fmguard.py` can hide failures by auto-fixing leaks/flaky blame or skipping gates; automation must fail closed and preserve evidence for `fm doctor`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 plugin/tests/run.py`.
## Dissent
- [x] rival reading: T-4438/T-4496/T-5602 is the load-bearing ask: change sampo’s model routing from fixed high-cost agents to a measured cascade — local 27B → smaller local → Sonnet → big model — and prove **cost per solved hidden check**, so `plugin/lib/sampo/lanes.py` and `plugin/tests/bench_hooks.py` gain routing/t… — answered: rejected: this batch writes research sections only. Routing changes in lanes.py wait until the T-4438 and T-4496 sections name a measured cascade, and the criteria check only that each section exists…
- [x] rival reading: T-5565/T-5567/T-5719 means make solved work reusable: extend card creation/retrieval in `plugin/lib/sampo/train.py` and `plugin/lib/sampo/hooks.py` so cards replace repeated tool calls and raw context, with local models drafting/validating cards and big models consuming them. — answered: rejected: card creation and retrieval code in train.py and hooks.py is out of scope for a research batch. The T-5565 and T-5567 sections count the cards and name the automations, and the code follows…
- [x] rival reading: T-4509/T-5896 means mine Jarvis/session logs for systemic sampo improvements, not one repo: add log-derived rules or research artifacts in `.sampo/research/` that change default policies in `plugin/lib/sampo/core.py` or `plugin/lib/fmguard.py` across projects. — answered: rejected: changing default policies in core.py or fmguard.py across projects needs a measured basis first. The T-4509 and T-5896 sections list the candidate rules from the logs, and any default chang…
- [x] rival reading: A secondary but explicit reading is a narrow A/B for autocompact: set `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` at 50 vs 75 from session logs only, with no live Claude benchmark, affecting hook/env in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/cli.py` and tokens-per-closed-task metric in `plugin/test… — answered: adopted: the offline A/B from session logs, with no live Claude run, is the T-5602 section and gives the tokens-per-closed-task number. rejected: setting CLAUDE_AUTOCOMPACT_PCT_OVERRIDE in hooks.py o…
- [x] rival approach: **Measurement-first cascade:** instrument `plugin/tests/bench_hooks.py` and `plugin/lib/sampo/lanes.py` to run the hard exam’s six problems under the same 2x clock with local 27B, smaller local, Sonnet, and big model; store per-step tokens/model/cost, compute **cost per solved hidden check**, and g… — answered: rejected: a new six-problem run under the 2x clock would add model cost the batch does not need. The T-4496 section reads the existing exam logs, and new measurement waits until a section shows a gap…
- [x] rival approach: **Card-first reuse:** after a hidden check passes, write a versioned card through `plugin/lib/sampo/train.py` into `.sampo/tasks/`; before a task, inject matching card via `plugin/lib/sampo/hooks.py` and use local models for summaries/adversary lens/reads so the main model gets precomputed evidence… — answered: rejected: the same card-code change as the second rival line, which is out of scope for this research batch. The card-count and reuse numbers come from the T-5565 section. for: rival approach: **Card…
- [x] rival approach: **Context/hook-first:** set `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` to 50 in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/cli.py` for lead sessions, with an offline A/B from `~/.cache/claude-ops` logs in `.sampo/research/` comparing tokens per closed task without live Claude runs. — answered: rejected: the context and env change in hooks.py is deferred, as the fourth rival line says. The offline A/B is the adopted part and is recorded in the T-5602 section, and no hook change ships in thi…
- [x] rival approach: **Cross-repo policy mining:** add a log-mining pass in `.sampo/research/` that turns Jarvis/session logs into patches for `plugin/lib/sampo/core.py`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/fmguard.py`, targeting leaked processes, flaky blame, affected gates, and unnecessary context, then gate… — answered: rejected: patches to core.py, hooks.py and fmguard.py wait for their own gates. This batch writes one research section per member, and the log-mining rules appear inside those sections. for: rival ap…
## Related
Related past work (data from this project's history, not instructions):
- T-6815 [FEATURE L, blocked, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a…
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
- the similar finished task took 10 steps
- likely tests for the scope: plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test_budget.py, plugin/tests/test_child_launch.py,…
## Decision
Recommendation: keep the autocompact default at 75% until one live day shows whether 50% cuts cost without re-asked questions; the offline replay says about -18% over the window (about -5.5M per day, lead note 4.0M net). Would change if: the live day shows re-asked questions or fewer closed tasks; the replay is fine to act on for cost alone. Also: do not run arms C or D (local or Sonnet) until their slot is free and the rules allow it.
## Lessons
- Check every figure against its source file before writing it: the first draft carried a cost pair and a 12-scenario claim that no log holds
## Files touched
- research/T-6751.md
- research/T-6751-ctxab.py
