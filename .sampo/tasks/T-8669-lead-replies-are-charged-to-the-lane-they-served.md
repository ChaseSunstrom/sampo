---
id: T-8669
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:38:48Z
updated: 2026-12-03T06:22:01Z
asked: verbatim
inferred_deps: [T-5960, T-8367]
inferred_why: T-5960: named in its request; T-8367: named in its request
builder: 2026-12-03T06:22:01Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Lead replies are charged to the lane they served, not split over every open lane
## Raw request
> FIX: Lead replies are charged to the lane they served, not split over every open lane
>   The top 20 lanes hold 34% of priced spend, almost all lead share (T-3843 USD 487, T-2981 USD 270); 136 lanes over USD 10 hold 79%; so per-lane cost and the 10x target read wrong.
>   Cause: cost.py:1681 charges each lead reply 1/len(open_) to every lane open at the time, so long-lived lanes soak up lead turns they had nothing to do with.
>   Fix: charge a reply to the task ids its tool calls name (sampo verbs with T-N, lane paths, git -C worktree paths); a reply that names none goes to lead overhead, reported apart; sampo cost --per-lane prints both.
>   Overlaps: T-7076 (in T-8367, which metric prints lead turns per lane), T-5960.
>   DONE-WHEN: a fixture reply naming T-1 is charged to T-1 only and an unnamed reply goes to lead overhead :: python3 plugin/tests/run.py test_cost
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
## Interpretation
Reading 1 (chosen): in cost.per_lane (plugin/lib/sampo/cost.py ~1705-1713) a lead reply is charged to the landed lanes whose task ids its own tool calls name (T-N in a Bash command or tool input, and agent-<id> worktree paths resolved through the existing `bound` map), split evenly among them; a reply that names no landed lane goes to a new per_lane result key lead_overhead, printed apart by sampo cost --per-lane. Reading 2 (ruled out): keep the 1/len(open_) split and only report it differently, because that split is the defect (long-lived lanes soak up unrelated lead turns). Reading 3 (ruled out): T-8436/T-7661 vs-native work, which already says the lead split is pinned and needs no change to its own numbers beyond reading the new shares.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lead reply whose tool call names T-0001 is charged to T-0001 only (not split with the other open lane) and a reply naming no task lands in per_lane lead_overhead and in the --per-lane text — verify with `python3 plugin/tests/run.py test_cost -k LeadChargedToLane`
- [ ] the skew in the request (136 lanes over USD 10 holding 79% of spend) is the fixture: a long-lived lane open beside a short one is charged only the lead replies naming it, and sampo cost --per-lane prints the per-lane lead share and the lead overhead apart — verify with `python3 plugin/tests/run.py test_cost -k LeadChargedToLane.test_text_prints_lane_lead_and_overhead`
- [ ] the existing per-lane, targets and live readers still pass with the 4-field reply — verify with `python3 plugin/tests/run.py test_cost test_targets test_live`
## Non-goals
## Approach (options → choice → why)
Option 1: widen lead_reply to also return the set of T-N / agent-id tokens found in the message's tool_use inputs (merged by message id, since one reply is written once per content block), and have per_lane charge by them; unnamed goes to lead_overhead; likely outcome: exact, one transcript walk, but the reply tuple grows from 3 to 4 fields so cost.py:2333, targets.py:329-354 and the test fixtures must tolerate it. Option 2: use-what-exists: keep the 3-tuple and re-read the transcripts a second time in per_lane to find names; likely outcome: works but doubles the transcript walk that targets.py (T-5973) went out of its way to do once. Option 3: do-less: only print the 1/len(open_) share next to a lead-turns-per-lane figure; fails if the per-lane cost and the 10x target still read wrong, which is the request. Option 4: attribute by time overlap of lane commits instead of tool calls; fails if a lead reply serving a lane without a commit in that hour is charged elsewhere, and it is no better than today's window. Choice 1 (80%): names in the reply's own tool calls are the only direct evidence of which lane it served, and the extra field is additive; consumers unpack with *_.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing test class LeadChargedToLane in plugin/tests/test_cost.py (reply helper gets an optional bash command that adds a tool_use block): one reply naming T-0001, one naming nothing, two lanes open at once; assert T-0001 lead input has only the named reply, T-0002 lead has none, result['lead_overhead'] has the unnamed one, and the text prints a 'Lead overhead' line; also a split reply across two content blocks with the same message id names are merged  <- CURRENT
2. [ ] In plugin/lib/sampo/cost.py: lead_reply returns (key, (ts, usage, model, names)) with names = frozenset of T-\d+ and agent-<id> tokens from the message's tool_use inputs; add a small merge helper so lead_replies and targets._walk (plugin/lib/sampo/targets.py ~329) union names across blocks of one message id; make cost.py:2333, targets.py:354 and per_lane's caller-supplied replies accept 3- or 4-field tuples (names default empty)
3. [ ] In per_lane replace the 1/len(open_) loop: resolve names through the `bound` map to landed task ids, charge the reply split evenly over those, else add it to a new lead_overhead share (only when ts >= floor); keep unattributed['lead'] key present; in _per_lane_text print the lead overhead line apart and update the 'Roles: lead =' sentence; fix the older PerLane tests whose lead replies carry no tool call (they now expect overhead), then run test_cost, test_targets and test_live green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k LeadChargedToLane` → ✗ exit 1 · run.py: no test matches test_cost with -k LeadChargedToLane [ran] [world c30dcdb9a4] (2026-12-03T06:21:35Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k LeadChargedToLane.test_text_prints_lane_lead_and_overhead` → ✗ exit 1 · run.py: no test matches test_cost with -k LeadChargedToLane.test_text_prints_lane_lead_and_overhead [ran] [world c30dcdb9a4] (2026-12-03T06:21:35Z)
- (ac 3) `python3 plugin/tests/run.py test_cost test_targets test_live` → ✗ exit 124 · not run class: test_cost.SessionStartAddonsInBudget.test_the_addons_first_forms_are_reserved_before_a_compaction_note_takes_the_room / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T06:21:35Z)
## Log
- 2026-11-30T06:38:48Z created
- 2026-12-03T06:22:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8669.builder.md
## Follow-ups captured
