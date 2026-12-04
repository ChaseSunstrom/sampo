---
id: T-6309
type: PERFORMANCE
tier: M
status: active
priority: normal
scope: []
depends_on: [T-5731]
source: user
created: 2026-11-25T07:58:51Z
updated: 2026-12-03T21:07:23Z
asked: derived
builder_model: haiku
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T10:51:45Z
plan0_scope: []
pilot_for: 2026-11-29T19:43:39Z
review_tree: 5599e2717eba
pilot_tip: 8645d3c48e5a89d01aa4145653263486a6d0c14a
pilot_code: 0f596f0c36cc
pilot_ok: [edge:8645d3c48e5a89d01aa4145653263486a6d0c14a, operator:8645d3c48e5a89d01aa4145653263486a6d0c14a, maintainer:8645d3c48e5a89d01aa4145653263486a6d0c14a]
changes_asked: lane-pilot
changes_asked_tree: 39589cb3259d
deferred_to: T-8201
deferred_tree: 5599e2717eba
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/sandbox.py, 3 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/register.tsx, plugin/hooks/hook, plugin/lib/fmguard.py, 3 left out
pilot_started: 1795782973
resolves: [merge_conflict@2026-11-27T12:36:13Z]
pilot_reason: 
pilot_done_at: 2026-11-29T19:57:18Z
pilot_exc_tip: bda9e68cf330e2f6d657bb560355f0936a6b8a2f
pilot_exc_tries: 1
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a3365bf1b852a5962
pilot_outcome: accepted
pilot_done_for: 2026-11-29T19:43:39Z
pilot_done_tip: fa8db0cb3f9472450a50661727f001c040a0b940
lane_branch: worktree-wf_ad56f92a-023-88
reviewed_tip: a5dc190d969ace2fa598ad750ec7e76ca24c2fd2
accepted_tip: a5dc190d969ace2fa598ad750ec7e76ca24c2fd2
accepted_at: 1796332043.4
parked_tip: ed2d6bb81d57eb41bf61dd397a8806293eeb6982
parked_for: T-9748
builder: 2026-12-03T05:01:04Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-88
lane_started: 2026-12-03T06:17:35Z
dead_ask_said: 95edad3c99942bfb4596b2a6379b4882a7c9e8eb
---
# Lead investigation streaks go to a Haiku scout: kith's lead spent 10,385 Opus turns ($1,227, 18.9% of its usage) reading grep, sed, Read, cat, tail, ls and git output one call at a time. After the 3rd read-only lead call in a row, a PreToolUse note names one fm-scout brief for the question, and a streak of 5+ is a turn-waste cause in sampo cost --turns
## Raw request
> Lead investigation streaks go to a Haiku scout: kith's lead spent 10,385 Opus turns ($1,227, 18.9% of its usage) reading grep, sed, Read, cat, tail, ls and git output one call at a time. After the 3rd read-only lead call in a row, a PreToolUse note names one fm-scout brief for the question, and a streak of 5+ is a turn-waste cause in sampo cost --turns
## Interpretation
A lead session (the main thread, never a builder, fixer or other subagent) that makes 3 read-only calls in a row (Read, Grep, Glob, or a Bash command whose words only read: grep, sed -n, cat, head, tail, ls, find, git log/show/diff/status, sampo show/list verbs) gets one short PreToolUse note naming a sampo:fm-scout brief built from the streak's own targets. Streaks of 5+ are recorded as a turn-waste cause. Reading 2: refuse the 4th read. Rejected: a refusal costs a turn itself and blocks quick legitimate checks.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the 3rd consecutive read-only lead call gets one note naming the scout brief, a builder or subagent never does, and an edit or a non-read call resets the count — verify with `python3 plugin/tests/run.py test_hooks -k ScoutStreak`
- [ ] sampo cost --turns lists investigation streaks of 5+ with their tokens — verify with `python3 plugin/tests/run.py test_cost -k ScoutStreak`
## Non-goals
## Approach (options → choice → why)
1) Counter in the hook's own state file: PreToolUse classifies the call, counts the lead's read-only streak, resets on any edit or non-read call, notes once per streak with a scout brief naming the files and patterns read so far. Likely outcome: the lead hands longer investigations to Haiku; one small state write per call, no subprocess. 2) Refuse the 4th read-only call. Fails if: a legitimate quick check needs four reads; each refusal costs a turn, which is the cost being cut. 3) Do less: rules text only. Fails if: the same rule already existed during kith's 10,385 read turns, so text alone did not change behaviour. 4) Use what exists: the PreToolUse hook state (hooks.py _pre_tool_use), the hook payload's agent id for telling the lead from a subagent, T-5731's turn-waste ledger for the streak cause, the sampo:fm-scout agent and its brief shape. Likely outcome: no new mechanism, a classifier, a counter and one note. Choice: 1 built on 4 (80%). Risks and rollback: note noise in the lead's context (bounded: one note per streak, under 200 characters); a misclassified write treated as a read (classifier is an allow-list of read words, so an unknown command resets the streak). Rollback: one constant turns the note off.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ScoutStreak red on trunk in test_hooks and test_cost
2. [x] PreToolUse counts the lead's consecutive read-only calls (an allow-list of read words, Read, Grep, Glob) in the hook's own state file, no subprocess, and notes once per streak with a scout brief built from the streak's targets
3. [x] the streak cause in the turn-waste ledger and cost --turns; docs/map line
## Resume here
<!-- auto -->
- 2026-11-29T21:43:01Z steps 3/3 done
- git: worktree-agent-a3365bf1b852a5962; 1 uncommitted: plugin/tests/test_fast_equiv.py
- touched since last checkpoint: plugin/tests/test_fast_equiv.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → ✗ exit 1 · Ran 4 tests in 7.5s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 5.4 s) / FAILED (1 classes: test_hooks.ScoutStreak) [ran] [tree f49e2e503408] [world c30dcdb9a4] (2026-11-25T10:53:39Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → ✗ exit 1 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.ScoutStreak) [ran] [tree f49e2e503408] [world c30dcdb9a4] (2026-11-25T10:53:41Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → ✗ exit 1 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.9 s) / FAILED (1 classes: test_hooks.ScoutStreak) [ran] [tree 0e41ebe61a84] [world c30dcdb9a4] (2026-11-25T10:54:36Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.2 s) / OK [ran] [tree 0e41ebe61a84] [world c30dcdb9a4] (2026-11-25T10:54:38Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.2 s) / OK [ran] [tree 0e41ebe61a84] [world c30dcdb9a4] (2026-11-25T10:54:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.8 s) / OK [ran] [tree 6edf189a1f58] [world c30dcdb9a4] (2026-11-25T10:54:54Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.8 s) / OK [ran] [tree 6edf189a1f58] [world c30dcdb9a4] (2026-11-25T10:54:54Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.8 s) / OK [ran] [tree 5540da076a85] [world c30dcdb9a4] (2026-11-25T10:55:08Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.8 s) / OK [ran] [tree 5540da076a85] [world c30dcdb9a4] (2026-11-25T10:55:08Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.3 s) / OK [ran] [tree 5540da076a85] [world c30dcdb9a4] (2026-11-25T10:55:10Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.1 s) / OK [ran] [tree 38dff0b7be59] [world c30dcdb9a4] (2026-11-25T10:56:27Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.1 s) / OK [ran] [tree 38dff0b7be59] [world c30dcdb9a4] (2026-11-25T10:56:29Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 4 tests in 1.3s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.1 s) / OK [ran] [tree 67836aa14ec3] [world c30dcdb9a4] (2026-11-25T10:57:18Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 0.8 s) / OK [ran] [tree 67836aa14ec3] [world c30dcdb9a4] (2026-11-25T10:57:20Z)
- (step 3) `python3 plugin/tests/run.py test_big_read test_nav_nudge test_left_out test_docs` → exit 0 · Ran 91 tests in 17.4s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, DocsImpactResolve 2s; cpu 27.5 s); 74 more green in the cache / OK [ran] [tree 67836aa14ec3] [world c30dcdb9a4] (2026-11-25T10:57:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 69aa88c39d94] (2026-11-25T11:11:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 69aa88c39d94] (2026-11-25T19:42:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 69aa88c39d94] (2026-11-25T19:42:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 648c8b818e73] (2026-11-25T19:48:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 648c8b818e73] (2026-11-25T19:48:23Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 648c8b818e73] (2026-11-25T21:12:58Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 648c8b818e73] (2026-11-25T21:12:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7e9237a1b861] (2026-11-25T22:22:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7e9237a1b861] (2026-11-26T03:55:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 71012aac0004] (2026-11-26T22:47:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 71012aac0004] (2026-11-26T22:47:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 71012aac0004] (2026-11-26T22:47:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 71012aac0004] (2026-11-26T22:47:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4d5043764cdd] (2026-11-26T22:55:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4d5043764cdd] (2026-11-26T22:55:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4d5043764cdd] (2026-11-26T22:55:04Z)
- (audit intent) `fm audit run (findings deferred to T-6983)` → ok [tree 4d5043764cdd] (2026-11-26T22:55:04Z)
- (audit maintainer) `fm audit run (findings deferred to T-6983)` → ok [tree 4d5043764cdd] (2026-11-26T22:55:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a6d94b10b281] (2026-11-27T12:48:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 560c59b31959] (2026-11-27T12:55:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 560c59b31959] (2026-11-27T12:55:20Z)
- (audit intent) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:55:21Z)
- (audit operator) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:55:21Z)
- (audit maintainer) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:55:21Z)
- (audit intent) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:56:41Z)
- (audit adversary) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:56:41Z)
- (audit edge) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:56:42Z)
- (audit operator) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:56:42Z)
- (audit maintainer) `fm audit run (findings deferred to T-7340)` → ok [tree 560c59b31959] (2026-11-27T12:56:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 560c59b31959] (2026-11-27T13:00:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:08:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:08:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:08:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:08:49Z)
- (audit adversary) `fm audit run (findings deferred to T-7349)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:08:49Z)
- (audit intent) `fm audit run (findings deferred to T-7349)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:09:34Z)
- (audit adversary) `fm audit run (findings deferred to T-7349)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:09:34Z)
- (audit edge) `fm audit run (findings deferred to T-7349)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:09:34Z)
- (audit operator) `fm audit run (findings deferred to T-7349)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:09:34Z)
- (audit maintainer) `fm audit run (findings deferred to T-7349)` → ok [tree 8aba8ab4dcac] (2026-11-27T13:09:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dc662314cf73] (2026-11-27T13:19:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dc662314cf73] (2026-11-27T13:19:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree dc662314cf73] (2026-11-27T13:19:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dc662314cf73] (2026-11-27T13:22:30Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dc662314cf73] (2026-11-27T13:22:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree dc662314cf73] (2026-11-27T13:22:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 41a0c30cf8d9] (2026-11-27T13:31:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 41a0c30cf8d9] (2026-11-27T13:31:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 41a0c30cf8d9] (2026-11-27T13:31:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b5ef501c3a3b] (2026-11-27T13:39:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b5ef501c3a3b] (2026-11-27T13:39:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f0d223a3e92e] (2026-11-27T13:46:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f0d223a3e92e] (2026-11-27T13:46:47Z)
- (audit adversary) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:46:48Z)
- (audit edge) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:46:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:46:50Z)
- (audit intent) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:57:14Z)
- (audit adversary) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:57:14Z)
- (audit edge) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:57:14Z)
- (audit operator) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:57:15Z)
- (audit maintainer) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T13:57:15Z)
- (audit intent) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:21:00Z)
- (audit adversary) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:21:01Z)
- (audit edge) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:21:01Z)
- (audit operator) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:21:02Z)
- (audit maintainer) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:21:02Z)
- (audit intent) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:27:27Z)
- (audit adversary) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:27:27Z)
- (audit edge) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:27:28Z)
- (audit operator) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:27:28Z)
- (audit maintainer) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:27:28Z)
- (audit intent) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:47:10Z)
- (audit adversary) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:47:11Z)
- (audit edge) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:47:11Z)
- (audit operator) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:47:11Z)
- (audit maintainer) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T14:47:11Z)
- (audit intent) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T15:32:41Z)
- (audit adversary) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T15:32:41Z)
- (audit edge) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T15:32:41Z)
- (audit operator) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T15:32:41Z)
- (audit maintainer) `fm audit run (findings deferred to T-7359)` → ok [tree f0d223a3e92e] (2026-11-27T15:32:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b06e9cf831f4] (2026-11-27T15:48:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b06e9cf831f4] (2026-11-27T15:48:45Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 23 tests in 3.4s (1 jobs, 16 at a time; slowest: ScoutStreak 3s; cpu 2.6 s) / OK [ran] [tree fb3be1482007] [world c30dcdb9a4] (2026-11-27T15:48:56Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 9 tests in 1.4s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.2 s) / OK [ran] [tree fb3be1482007] [world c30dcdb9a4] (2026-11-27T15:48:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fb3be1482007] (2026-11-27T16:21:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fb3be1482007] (2026-11-27T16:21:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fb3be1482007] (2026-11-27T16:21:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fb3be1482007] (2026-11-27T16:23:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree fb3be1482007] (2026-11-27T16:23:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fb3be1482007] (2026-11-27T16:23:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cdaccc9e766c] (2026-11-27T16:28:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cdaccc9e766c] (2026-11-27T16:28:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cdaccc9e766c] (2026-11-27T16:28:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cdaccc9e766c] (2026-11-27T16:29:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cdaccc9e766c] (2026-11-27T16:29:09Z)
- (audit intent) `fm audit run (findings deferred to T-7397)` → ok [tree cdaccc9e766c] (2026-11-27T16:29:10Z)
- (audit adversary) `fm audit run (findings deferred to T-7397)` → ok [tree cdaccc9e766c] (2026-11-27T16:29:10Z)
- (audit maintainer) `fm audit run (findings deferred to T-7397)` → ok [tree cdaccc9e766c] (2026-11-27T16:29:10Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 3.2s (27 jobs, 8 at a time; slowest: ScoutStreak.test_git_and_sampo_reads_count_and_a_write_or_an_output_flag_does_not 1s, ScoutStreak.test_a_held_scout_lock_never_blocks_the_call 1s, ScoutStreak.test_a_streak_that_ends_with_the_turn_logs_its_extra_reads 1s; cpu 7.0 s) / OK [ran] [tree 7471469fea54] [world c30dcdb9a4] (2026-11-27T19:25:56Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k TurnWaste` → exit 0 · Ran 58 tests in 4.5s (58 jobs, 8 at a time; slowest: TurnWaste.test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why 1s, TurnWaste.test_turn_waste_hook_past_the_watch_that_answers_is_not_a_lost_turn 1s, TurnWaste.test_turn_waste_watch_covers_the_hook_ms_write_after_the_decision 1s; cpu 13.7 s) / OK [ran] [tree 7471469fea54] [world c30dcdb9a4] (2026-11-27T19:26:02Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k ReviewFindingsCli` → exit 0 · Ran 8 tests in 2.1s (1 jobs, 8 at a time; slowest: ReviewFindingsCli 1s; cpu 1.7 s) / OK [ran] [tree 7471469fea54] [world c30dcdb9a4] (2026-11-27T19:26:06Z)
- (step 3) `python3 plugin/tests/run.py test_nav_nudge` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 8 at a time; slowest: ; cpu 4.4 s); 6 more green in the cache / OK [ran] [tree 7471469fea54] [world c30dcdb9a4] (2026-11-27T19:26:12Z)
- (step 3) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 19 tests in 18.2s (19 jobs, 8 at a time; slowest: Stages.test_the_work_of_an_earlier_lane_still_counts_after_the_child_is_handed_out_again 2s, Stages.test_a_merge_with_a_hand_resolved_conflict_is_held 2s, Stages.test_a_clean_rebase_of_a_reviewed_commit_is_still_carried 2s; cpu 26.7 s); 12 more green in the cache / OK [ran] [tree 7471469fea54] [world c30dcdb9a4] (2026-11-27T19:26:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7471469fea54] (2026-11-27T20:50:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7471469fea54] (2026-11-27T20:50:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7471469fea54] (2026-11-27T20:50:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9e3f641d6e3a] (2026-11-27T20:58:37Z)
- (audit intent) `fm audit run (findings deferred to T-7471)` → ok [tree 9e3f641d6e3a] (2026-11-27T20:58:37Z)
- (audit adversary) `fm audit run (findings deferred to T-7471)` → ok [tree 9e3f641d6e3a] (2026-11-27T20:58:38Z)
- (audit edge) `fm audit run (findings deferred to T-7471)` → ok [tree 9e3f641d6e3a] (2026-11-27T20:58:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-7471)` → ok [tree 9e3f641d6e3a] (2026-11-27T20:58:39Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 33.4s (27 jobs, 16 at a time; slowest: ScoutStreak.test_git_and_sampo_reads_count_and_a_write_or_an_output_flag_does_not 1s, ScoutStreak.test_a_held_scout_lock_never_blocks_the_call 1s, ScoutStreak.test_a_second_identical_streak_in_a_session_is_noted_again 1s; cpu 12.8 s; waited 27 s of 33 s wall for a slot (81%), 340 s summed over jobs) / OK [ran] [tree b386616ab2d2] [world c30dcdb9a4] (2026-11-29T17:10:47Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 9 tests in 9.0s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.6 s; waited 7 s of 9 s wall for a slot (78%), 7 s summed over jobs) / OK [ran] [tree b386616ab2d2] [world c30dcdb9a4] (2026-11-29T17:10:58Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 3.9s (1 jobs, 16 at a time; slowest: ScoutStreak 3s; cpu 3.1 s) / OK [ran] [tree bbf16b501613] [world c30dcdb9a4] (2026-11-29T17:46:09Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 9 tests in 1.6s (1 jobs, 16 at a time; slowest: ScoutStreak 0s; cpu 1.4 s) / OK [ran] [tree bbf16b501613] [world c30dcdb9a4] (2026-11-29T17:46:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 8.0s (1 jobs, 16 at a time; slowest: ScoutStreak 7s; cpu 3.7 s) / OK [ran] [tree bbf16b501613d6623b8e5c64d333b1dac41bef5c] [world c30dcdb9a4] (2026-11-29T17:46:37Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 9 tests in 2.1s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.6 s) / OK [ran] [tree bbf16b501613d6623b8e5c64d333b1dac41bef5c] [world c30dcdb9a4] (2026-11-29T17:46:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:55:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:55:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:55:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:55:16Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 19.0s (1 jobs, 16 at a time; slowest: ScoutStreak 8s; cpu 9.6 s) / OK [ran] [tree 00401009c5d2992821c918f7719c8cc7309983f2] [world c30dcdb9a4] (2026-11-29T17:56:49Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 10 tests in 4.5s (1 jobs, 16 at a time; slowest: ScoutStreak 2s; cpu 1.7 s) / OK [ran] [tree 00401009c5d2992821c918f7719c8cc7309983f2] [world c30dcdb9a4] (2026-11-29T17:56:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:58:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:58:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:58:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:58:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree bbf16b501613] (2026-11-29T17:58:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 00401009c5d2] (2026-11-29T18:03:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 00401009c5d2] (2026-11-29T18:03:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 00401009c5d2] (2026-11-29T18:03:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 00401009c5d2] (2026-11-29T18:03:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 00401009c5d2] (2026-11-29T18:03:25Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 9.3s (27 jobs, 16 at a time; slowest: ScoutStreak.test_a_held_scout_lock_never_blocks_the_call 1s, ScoutStreak.test_git_and_sampo_reads_count_and_a_write_or_an_output_flag_does_not 1s, ScoutStreak.test_a_second_identical_streak_in_a_session_is_noted_again 0s; cpu 7.3 s; waited 8 s of 9 s wall for a slot (83%), 69 s summed over jobs) / OK [ran] [tree 6cc43f2fdf0a] [world c30dcdb9a4] (2026-11-29T19:42:22Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 10 tests in 2.1s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.6 s) / OK [ran] [tree 6cc43f2fdf0a] [world c30dcdb9a4] (2026-11-29T19:42:24Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → exit 0 · Ran 27 tests in 15.7s (27 jobs, 16 at a time; slowest: ScoutStreak.test_git_and_sampo_reads_count_and_a_write_or_an_output_flag_does_not 2s, ScoutStreak.test_a_bash_read_counts_and_a_write_resets_the_streak 1s, ScoutStreak.test_the_streak_row_at_its_end_records_every_read_call 1s; cpu 7.9 s; waited 13 s of 16 s wall for a slot (83%), 117 s summed over jobs) / OK [ran] [tree 6cc43f2fdf0afeee76e56587fab3491b9bbda0c2] [world c30dcdb9a4] (2026-11-29T19:44:02Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → exit 0 · Ran 10 tests in 3.1s (1 jobs, 16 at a time; slowest: ScoutStreak 1s; cpu 1.6 s) / OK [ran] [tree 6cc43f2fdf0afeee76e56587fab3491b9bbda0c2] [world c30dcdb9a4] (2026-11-29T19:44:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6cc43f2fdf0a] (2026-11-29T19:50:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6cc43f2fdf0a] (2026-11-29T19:50:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5599e2717eba] (2026-11-29T19:56:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5599e2717eba] (2026-11-29T19:56:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5599e2717eba] (2026-11-29T19:57:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5599e2717eba] (2026-11-29T19:57:01Z)
- (audit edge) `fm audit run (findings deferred to T-8201)` → ok [tree 5599e2717eba] (2026-11-29T19:57:02Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScoutStreak` → ✗ exit 1 · run.py: no test matches test_hooks with -k ScoutStreak [ran] [world c30dcdb9a4] (2026-12-03T05:00:43Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ScoutStreak` → ✗ exit 1 · run.py: no test matches test_cost with -k ScoutStreak [ran] [world c30dcdb9a4] (2026-12-03T05:00:43Z)
- (audit intent) `builder self-review at tip bab2443b92; lead check: trunk merged, criteria re-run in the lane` → test_hooks -k ScoutStreak 28 tests OK; test_cost -k ScoutStreak 10 tests OK; diff matches the task (3rd read-only call note, 5+ ledger cause) [tree 848a2337a378] (2026-12-03T13:18:23Z)
- (audit adversary) `builder self-review at tip bab2443b92; lead check: trunk merged, criteria re-run in the lane` → read hooks.py streak code: session id regex-checked before path use, targets stripped to path chars and Bash targets name the verb only (no secret), O_NOFOLLOW and regular-file check on state read, lock polled with a deadline, no exec; no hole [tree 848a2337a378] (2026-12-03T13:18:24Z)
- (audit edge) `builder self-review at tip bab2443b92; lead check: trunk merged, criteria re-run in the lane` → test_hooks ScoutStreak 28 OK covering parallel batch, reset on write, repeated streak, no transcript, subagent exclusion; damaged state reads as no streak [tree 848a2337a378] (2026-12-03T13:18:24Z)
- (audit intent) `builder self-review at tip a5dc190d96; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_hooks ScoutStreak 28 ok, test_cost ScoutStreak 10 ok; repo-shape 236 tests ok after Recorded fix; intent: 3rd read-only lead call notes a scout brief, 5+ streak row in cost --turns [tree 42d7289f37f0] (2026-12-03T21:07:13Z)
- (audit adversary) `builder self-review at tip a5dc190d96; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read hooks.py scout code: session id regex-limited, state read O_NOFOLLOW nonblock regular-file only, targets sanitized to word chars cut to 20, Bash names verb only, advisory only, failures caught and logged, no guard decision touched; secfindings has no T-6309 section [tree 42d7289f37f0] (2026-12-03T21:07:13Z)
- (audit edge) `builder self-review at tip a5dc190d96; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: parallel batch is one turn, no transcript counts per call, subagent/worker/pilot never count, damaged state file reads as no streak; ScoutStreak classes ok [tree 42d7289f37f0] (2026-12-03T21:07:14Z)
## Log
- 2026-11-25T07:58:51Z created
- 2026-11-25T08:10:38Z set depends_on=['T-5731']
- 2026-11-25T10:50:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6309.builder.md
- 2026-11-25T10:51:45Z focused
- 2026-11-25T10:51:45Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T10:58:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T11:11:21Z lane pilot: changes needed: intent, adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T12:36:12Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cost.py, plugin/lib/sampo/selfcheck.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T12:39:15Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-27T12:55:24Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T12:56:44Z lane pilot: Next: sampo next
- 2026-11-27T13:19:19Z lane pilot: changes needed: intent, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T13:46:58Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T13:57:16Z lane pilot: Next: sampo next
- 2026-11-27T14:47:13Z lane pilot: Next: sampo next
- 2026-11-27T15:32:43Z speed note: 18 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/sentinel.py: subprocess.run(base + ["-n", "0"], capture_output=True, timeout=10); plugin/lib/sampo/sentinel.py: out = subprocess.run(base + ["-o", "cat"], capture_output=True, text=True, erro…; plugin/lib/sampo/sentinel.py: out = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T15:32:48Z land: parked: conflicts with foreman/build: plugin/lib/sampo/core.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T15:43:56Z hypothesis: the pilot's findings and round-2/3 tests fail on five causes: flag names/values leak (cli _flag_of), near-miss what, streak numbering order, Bash target secret, scout/turn-id edges; rules out a merge artifact (serve.py==foreman/build)
- 2026-11-27T15:48:46Z lane pilot: tip moved during review (lane was at bda9e68cf330, now bda9e68cf330); nothing accepted, rerun the pilot
- 2026-11-27T16:29:13Z speed note: 18 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/sentinel.py: subprocess.run(base + ["-n", "0"], capture_output=True, timeout=10); plugin/lib/sampo/sentinel.py: out = subprocess.run(base + ["-o", "cat"], capture_output=True, text=True, erro…; plugin/lib/sampo/sentinel.py: out = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T16:37:06Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-27T16:37:07Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-27T20:58:41Z speed note: 18 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/sentinel.py: subprocess.run(base + ["-n", "0"], capture_output=True, timeout=10); plugin/lib/sampo/sentinel.py: out = subprocess.run(base + ["-o", "cat"], capture_output=True, text=True, erro…; plugin/lib/sampo/sentinel.py: out = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T21:25:00Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-27T21:27:29Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-27T22:47:47Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: T-6309 fix round 4, intent finding (out-of-scope diff) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T16:59:41Z steer: andon decided (lead, full autonomy): keep the T-6309 fix-round hunks in big.py and cli.py; they are this task's own redaction rounds. Merge foreman/build, fix the red_after_merge classes, keep the diff otherwise as is.
- 2026-11-29T17:00:54Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a430aa9e7661754d9 removed, work kept on worktree-agent-a430aa9e7661754d9 (forced: andon answered by the lead: scope kept; ANDON.md read and recorded in the task log)
- 2026-11-29T17:00:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6309.builder.md
- 2026-11-29T17:09:53Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a40ccbb1797b28441: its start point is now this checkout's (was 0a80798bb); work done in the other is not in this diff
- 2026-11-29T17:09:53Z focused
- 2026-11-29T17:10:03Z focused
- 2026-11-29T19:18:49Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-29T19:22:00Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-29T19:26:30Z blocked: T-6309 stopped a third time (red after merge) after 3 recoveries: attempt 1 at 2026-11-27T15:33:04Z (?); attempt 2 at 2026-11-27T18:46:58Z (?); attempt 3 at 2026-11-29T19:22:39Z (?)
- 2026-11-29T19:31:50Z unblocked
- 2026-11-29T19:32:39Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a40ccbb1797b28441 removed, work kept on worktree-agent-a40ccbb1797b28441 — recovery 1 of 2: the lane pilot asked for changes
- 2026-11-29T19:32:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6309.builder.md
- 2026-11-29T19:34:58Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3365bf1b852a5962: its start point is now this checkout's (was f97fe0b01); work done in the other is not in this diff
- 2026-11-29T19:34:58Z focused
- 2026-11-29T19:35:09Z focused
- 2026-11-29T21:24:36Z land: parked: its change lands in plugin/lib/fmguard.py::_reads_only_seg (task T-8155 (session 8f80c555)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T17:25:42Z red_after_merge fixed in lane: merged foreman/build; MIRRORS rehashed (fast_equiv Passthrough+Streak green); Typos red from merge fixed; redaction longest-first. Commits f439e60524, 44f11e2eee, ed2d6bb81d. Ready for the train.
- 2026-12-01T22:33:19Z blocked: T-6309 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-29T19:32:39Z (the lane pilot asked for changes); attempt 2 at 2026-11-29T21:36:26Z (?); attempt 3 at 2026-11-30T16:39:42Z (?)
- 2026-12-03T04:59:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3365bf1b852a5962 (branch worktree-agent-a3365bf1b852a5962 kept: not merged)
- 2026-12-03T04:59:53Z unblocked
- 2026-12-03T05:01:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6309.builder.md
- 2026-12-03T06:16:59Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-88: its start point is now this checkout's (was 7fbcea3f2); work done in the other is not in this diff
- 2026-12-03T06:16:59Z focused
- 2026-12-03T06:17:23Z focused
- 2026-12-03T13:18:15Z follow-ups settled: f-913f7e08 captured T-10364
## Follow-ups captured
- [captured T-10364] FIX: duplicate pilots run for one lane (T-6309 and T-6149 each had 2 sampo lane pilot processes): pilotsig, the runner and fm lane pilot --all start pilots with no per-lane lock (fix in blocked lane T-6846; make sure it lands) (f-913f7e08 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-5592 [PERFORMANCE M, done, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns… — lesson: A hook that counts a behaviour ac…
- T-6161 [FIX M, active, 3 steps] Reviewers and scouts can search. The agent files list Grep and Glob, which this Claude…
- decision 2026-11-22: T-5547 state guard: fail closed on any real state assignment unless every reached command is a bare-name text program (echo, printf, true, false, te…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: Lead read streaks of three or more calls now get a one-line note naming a sampo:fm-scout brief, and five in a row log an investigation_streak turn waste for sampo cost --turns (T-6309).
TITLE: Name a scout after three read-only lead calls in a row (T-6309)
LESSON: A streak of read-only lead calls is a look-up that belongs to a scout brief: count it per session and say so at the third call, not after the turns are spent.
NUMBERS: none: the effect on turn spend shows only after a land; no baseline was measured in this lane.
DOCS: docs/map/files-lib-8.md (the read streak entry)
LENSES: cost: one small JSON read and write per read-only call, about 100 agents; error: caught in the hook and logged, fails open with no note; races: unlocked per-session count, so concurrent reads can miscount; test: test_hooks ScoutStreak test_the_third_read_only_call_notes_once_naming_the_scout fails without the change; input: file paths and commands are cut to 20 plain characters into the note, and the session id is regex-checked before it forms a path.
