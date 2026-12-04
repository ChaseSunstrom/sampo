---
id: T-5886
type: FEATURE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:25:50Z
updated: 2026-11-27T17:18:14Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T16:26:27Z
plan0_scope: []
builder_returned: 2026-11-22T16:31:55Z
pilot_for: 2026-11-22T16:31:55Z
lane_stop: merged 2026-11-22T19:08:27Z
review_tree: 2fcb76abb044
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo card admit DIR...: a card folder written by any agent (a reused Claude Code Haiku subagent, a local model, a person) joins the authored store through the same confined-runner gate as cardauthor, so card writing no longer needs one headless writer call per card
## Raw request
> sampo card admit DIR...: a card folder written by any agent (a reused Claude Code Haiku subagent, a local model, a person) joins the authored store through the same confined-runner gate as cardauthor, so card writing no longer needs one headless writer call per card
## Interpretation
User 2026-11-22: use Haiku agents to write calling cards, reuse them, don't spawn one per card. cardauthor.author takes an ask callable and gates a draft with _gate/_try (loads, a real-run case and a refuse case, all pass in callcards.run_tests); there is no CLI that admits an already written folder. A reused Haiku subagent writes folders under an absolute drafts dir and tests them with SAMPO_CALLCARDS=DIR sampo card test NAME.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo card admit DIR [DIR...] admits each passing card folder into callcards.authored_dir with a ledger row (writer agent), refuses a failing or name-clashing one with the runner's lines, and a second admit of the same folder changes nothing — verify with `python3 plugin/tests/run.py test_callcards -k Admit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: admit a passing folder, refuse a failing one, refuse a clash with a plugin card, idempotent re-admit
2. [x] add the admit verb reusing cardauthor's parse/_gate/_try path (no second judge); record the ledger row
3. [x] help line and docs/map row
## Resume here
## Docs impact
docs/map/files-lib-5.md (a new admit line), plus the verb's help text in `cli.py
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_callcards -k Admit` → ✗ exit 1 · Ran 8 tests in 9.9s (1 jobs, 16 at a time; slowest: Admit 1s; cpu 1.5 s; waited 7 s of 10 s wall for a slot (72%), 7 s summed over jobs) / FAILED (1 classes: test_callcards.Admit) [ran] [tree bb9f8bd3cb9c] [world c30dcdb9a4] (2026-11-22T16:27:56Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Admit 2>&1 | tail -30` → ✗ exit 1 · Ran 8 tests in 11.6s (1 jobs, 16 at a time; slowest: Admit 5s; cpu 5.6 s) / FAILED (1 classes: test_callcards.Admit) [ran] [tree c406804e7073] [world c30dcdb9a4] (2026-11-22T16:29:02Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Admit 2>&1 | tail -12` → exit 0 · Ran 8 tests in 7.1s (1 jobs, 16 at a time; slowest: Admit 5s; cpu 5.4 s) / OK [ran] [tree 4b7b1b8b0c4f] [world c30dcdb9a4] (2026-11-22T16:29:14Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k Admit` → exit 0 · Ran 8 tests in 8.0s (1 jobs, 16 at a time; slowest: Admit 6s; cpu 5.5 s) / OK [ran] [tree 2fcb76abb044] [world c30dcdb9a4] (2026-11-22T16:31:09Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 27 tests in 22.2s (8 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 1s, BoardClose 1s; cpu 16.3 s; waited 5 s of 22 s wall for a slot (23%), 29 s summed over jobs); 99 more green in the cache / OK [ran] [tree 2fcb76abb044] [world c30dcdb9a4] (2026-11-22T16:31:33Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Admit` → exit 0 · Ran 8 tests in 7.1s (1 jobs, 16 at a time; slowest: Admit 6s; cpu 5.5 s) / OK [ran] [tree 2fcb76abb044] [world c30dcdb9a4] (2026-11-22T16:31:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2fcb76abb044] (2026-11-25T23:53:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2fcb76abb044] (2026-11-25T23:53:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2fcb76abb044] (2026-11-25T23:53:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2fcb76abb044] (2026-11-25T23:53:38Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Admit` → exit 0 · Ran 8 tests in 4.9s (1 jobs, 16 at a time; slowest: Admit 4s; cpu 4.5 s) / OK [ran] [tree da418de0c110] [world c30dcdb9a4] (2026-11-27T17:17:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7c475c355)` → as recorded before the merge, after lane tip 7c475c355 [tree da418de0c110] (2026-11-27T17:17:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7c475c355)` → as recorded before the merge, after lane tip 7c475c355 [tree da418de0c110] (2026-11-27T17:17:44Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7c475c355)` → as recorded before the merge, after lane tip 7c475c355 [tree da418de0c110] (2026-11-27T17:17:44Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7c475c355)` → as recorded before the merge, after lane tip 7c475c355 [tree da418de0c110] (2026-11-27T17:17:44Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7c475c355)` → as recorded before the merge, after lane tip 7c475c355 [tree da418de0c110] (2026-11-27T17:17:44Z)
## Log
- 2026-11-22T16:25:50Z created
- 2026-11-22T16:25:53Z set priority=urgent
- 2026-11-22T16:25:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5886.builder.md
- 2026-11-22T16:26:27Z focused
- 2026-11-22T16:26:27Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T16:31:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:08:27Z merged worktree-agent-aa5e3defc243a16fe in merge train
- 2026-11-26T00:08:53Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 bdf0247cafc6
- 2026-11-26T01:06:46Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 acd0dbcb1f1c
- 2026-11-26T02:56:37Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 6f6c3a71510c
- 2026-11-26T04:08:22Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 067df1da45ef
- 2026-11-26T19:49:13Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 8924ac398def
- 2026-11-26T22:48:21Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 c87ee5187418
- 2026-11-27T04:37:53Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; audit missing: adversary (security-sensitive: plugin/lib/sampo/cardauthor.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f49253cd3af 7c475c355 2a4fe7fa0de1
- 2026-11-27T12:16:20Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ 9f49253cd3af 7c475c355 e4ef49da996b
- 2026-11-27T14:36:17Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ 9f49253cd3af 7c475c355 30f8c0b4a3d3
- 2026-11-27T14:57:34Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ 9f49253cd3af 7c475c355 d6b21033a7a3
- 2026-11-27T15:52:43Z land: close refused: T-5886 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ 9f49253cd3af 7c475c355 851abed35733
- 2026-11-27T17:17:57Z done
- 2026-11-27T17:17:57Z land: close commit pending
- 2026-11-27T17:18:10Z committed 3ea609cfa (1 file)
- 2026-11-27T17:18:14Z land: close committed
- 2026-11-27T17:18:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa5e3defc243a16fe
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4838 [FEATURE L, done, 5 steps] T-3157 part 4: the calling-card authoring loop: card requests (pick misses, failed bench scenarios, repeated fixes and tool-call sequen…
- T-5613 [FEATURE M, done, 3 steps] Every row in calls.jsonl carries where the call came from (cli, smith, bench, test,… — lesson: A measurement that counts its own test t…
- T-5136 [FEATURE M, planned, 3 steps] Differential verification: a second writer must agree, or the card is provisional
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- similar past tasks were L: consider --tier L
- similar finished tasks took 3–5 steps
## Close fields
CHANGELOG: `sampo card admit DIR...` admits card folders written by any agent (a reused Haiku subagent, a local model, a person) into the authored store through cardauthor's confined gate, with a ledger row, and a repeat admit changes nothing (T-5886).
TITLE: sampo card admit: card folders any agent wrote join the store through the confined gate (T-5886)
LESSON: When a second entry path needs the gate an existing path already has, extract the gate's checks into one function (here `_valid_files`) and call it from both, so the two paths can't drift into two judges.
NUMBERS: none: a new verb, nothing measured before or after.
DOCS: docs/map/files-lib-5.md (a new admit line), plus the verb's help text in `cli.py
## Measurements
none: a new verb, nothing measured before or after.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- When a second entry path needs the gate an existing path already has, extract the gate's checks into one function (here `_valid_files`) and call it from both, so the two paths can't drift into two judges.
