---
id: T-8668
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:38:47Z
updated: 2026-12-03T15:04:15Z
asked: verbatim
inferred_deps: [T-8375]
inferred_why: T-8375: named in its request
builder_model: haiku
lane_branch: worktree-wf_315d858f-8c5-117
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T08:17:44Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (969) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Captured items older than 14 days are triaged automatically, never left and never dropped
## Raw request
> FEATURE: Captured items older than 14 days are triaged automatically, never left and never dropped
>   tidy.py:296 only warns inbox_stale for a captured item past INBOX_STALE_DAYS; nothing acts on it, so self-filed captures pile up and duplicates go unmerged.
>   Fix: a daily pass sends each stale capture to one Haiku triage card with its dup-search matches: merge into the matching task (logged on both), promote to planned with a tier and one criterion, or defer with a reason; the item is never dropped; the run prints counts per outcome.
>   Overlaps: sampo triage (the deferred pile), T-8375.
>   DONE-WHEN: a stale capture in a fixture is merged, promoted or deferred with a reason and none is dropped :: python3 plugin/tests/run.py test_tidy
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
## Interpretation
Reading 1 (chosen): tidy gets a daily pass for captured briefs older than 14 days (STALE_CAPTURE_DAYS); each goes with its near-duplicate matches (recall.near_tasks) to one Haiku child (second._child, tool-less) that answers merge/promote/defer; with --apply the verdict is written (merge: logged on both tasks, the item closed with merged_into, promote: tier + one criterion + status planned, defer: reason logged, status deferred); nothing is ever dropped; the run prints counts per outcome. Reading 2 (ruled out): changing inbox_stale (30d warn, asserted by test_tidy DryRun) into the action, or a new sampo verb, because the request names tidy.py and its test and the warn stays for items the card could not answer.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a stale capture in a fixture is merged (logged on both tasks), promoted (tier, one criterion, planned) or deferred (reason logged), none is dropped, an unparseable or failed answer leaves the item captured, and the counts per outcome are returned — verify with `python3 plugin/tests/run.py test_tidy -k StaleCaptures`
- [ ] the daily night pass runs the stale-capture triage so self-filed captures and duplicates no longer pile up — verify with `python3 plugin/tests/run.py test_night -k StaleCaptures`
- [ ] the dry run (`sampo tidy --captures-only --json`) changes no brief and no model is called, it lists the stale captures to triage, and --apply is what writes the verdicts — verify with `python3 plugin/tests/run.py test_tidy -k StaleCapturesDryRun`
## Non-goals
## Approach (options → choice → why)
Option 1: new tidy.triage_stale_captures(p, briefs, apply, actions, ask=None) called from check_project, ask defaults to a Haiku child via second._child, `tidy --captures-only` plus a night job; likely outcome: small, testable by injecting ask, fits the existing finding/actions report. Option 2: use-what-exists: only lower INBOX_STALE_DAYS and reuse triage_deferred; likely outcome: still only warns, nothing acts, fails the request. Option 3: do-less: rule-only triage with no card (merge when near_tasks matches, else defer); fails if the request's Haiku card, promote verdict and tier/criterion are required, which they are. Option 4: a new callcards card dir under plugin/cards; fails if it is heavier than needed: a card needs gen/check/tests harness for a free-text judgement, while second._child already gives a budgeted tool-less Haiku call. Choice 1 (75%): smallest change that does what the request says and tests without a model.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_leftover_procs.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_tidy.py: class StaleCaptures (fixture with three captures aged 20d, one near-duplicate of an open task, one clear, one vague, plus a 5d one left alone; call tidy.triage_stale_captures with an injected ask returning merge/promote/defer and one garbage answer; assert statuses, logs on both merged tasks, no dropped, garbage stays captured, counts) and StaleCapturesDryRun (CLI tidy --captures-only --json changes nothing).
2. [ ] In plugin/lib/sampo/tidy.py add STALE_CAPTURE_DAYS = 14 and triage_stale_captures(p, briefs, apply, actions, ask=None): per stale captured brief gather recall.near_tasks matches, call ask (default _haiku_ask using second._child with model haiku, a short system prompt and JSON verdict parse, ValueError on no answer), apply via cli.mutate (merge: append_log on both and close the item with merged_into; promote: set tier, Acceptance criteria section with one criterion, status planned; defer: reason in log, status deferred), emit findings and a counts dict; never set dropped.
3. [ ] Wire it: call it from check_project when briefs have stale captures, add --captures-only to the tidy parser (cli.py near line 13087) and cmd_tidy, put counts per outcome in the printed report and the JSON, and add a night.py job ("stale captures", ["tidy", "--apply", "--captures-only"], small USD estimate).  <- CURRENT
4. [ ] Run python3 plugin/tests/run.py test_tidy and test_night -k StaleCaptures (a test that the jobs list holds the stale captures job; jobs list tests), then sampo check --affected; keep inbox_stale as is.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_tidy -k StaleCaptures` → ✗ exit 1 · run.py: no test matches test_tidy with -k StaleCaptures [ran] [world c30dcdb9a4] (2026-12-03T06:08:16Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k StaleCaptures` → ✗ exit 1 · run.py: no test matches test_night with -k StaleCaptures [ran] [world c30dcdb9a4] (2026-12-03T06:08:16Z)
- (ac 3) `python3 plugin/tests/run.py test_tidy -k StaleCapturesDryRun` → ✗ exit 1 · run.py: no test matches test_tidy with -k StaleCapturesDryRun [ran] [world c30dcdb9a4] (2026-12-03T06:08:16Z)
- (ac 1) `python3 plugin/tests/run.py test_tidy -k StaleCaptures` → ✗ exit 1 · run.py: no test matches test_tidy with -k StaleCaptures [ran] [world c30dcdb9a4] (2026-12-03T15:04:15Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k StaleCaptures` → ✗ exit 1 · run.py: no test matches test_night with -k StaleCaptures [ran] [world c30dcdb9a4] (2026-12-03T15:04:15Z)
- (ac 3) `python3 plugin/tests/run.py test_tidy -k StaleCapturesDryRun` → ✗ exit 1 · run.py: no test matches test_tidy with -k StaleCapturesDryRun [ran] [world c30dcdb9a4] (2026-12-03T15:04:15Z)
## Log
- 2026-11-30T06:38:47Z created
- 2026-12-03T06:09:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8668.builder.md
- 2026-12-03T08:17:44Z focused
- 2026-12-03T08:17:44Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T08:20:06Z focused
- 2026-12-03T15:04:00Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-117 (branch worktree-wf_315d858f-8c5-117 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8673 [FEATURE M, planned, 4 steps] Batch: lead and subagent context economy
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-8690 [FEATURE M, planned, 5 steps] one-shot quality round 2: cited claims, boundary rows, reuse inventory, range history, dead-end ledger
- decision 2026-11-01: [costly] Gen-2 Missions are written without fm ideas' four-round brainstorm while the account's weekly usage is past 80% (economy mode): each Missio…
