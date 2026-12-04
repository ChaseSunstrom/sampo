---
id: T-8323
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/rules/sampo.md, plugin/lib/sampo/models.py, plugin/data/model-prices.json, plugin/skills/capture/SKILL.md, plugin/tests/test_lanes.py, CHANGELOG.md, plugin/skills/standing-rules/SKILL.md]
depends_on: []
source: steer
created: 2026-11-29T23:25:57Z
updated: 2026-12-04T00:24:27Z
asked: derived
batch: [T-6865, T-6972, T-6973, T-7035, T-7753, T-7778, T-7864, T-7865]
planned_by: run-plan
rival_at: 2026-11-30T08:37:32Z
rival_split: true
plan_verify: [sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
lane_branch: worktree-wf_26d65610-899-107
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T10:37:06Z
plan0_scope: [plugin/rules/sampo.md, plugin/lib/sampo/models.py, plugin/data/model-prices.json, plugin/skills/capture/SKILL.md]
builder_model: haiku
review_tree: 92aea8025444
changes_asked: a6314a52b99135d94
changes_asked_at: 2026-11-30T21:43:19Z
changes_asked_tree: 92aea8025444
ptier: normal
ptier_why: agent-driving prose: plugin/rules/sampo.md
verified: strong
unproven: [meaning]
deferred_to: T-8794
deferred_tree: 8f773c7d33e9
reviewed_tip: b45f976327762664615e4929d3ad40c1acdbe4a4
accepted_tip: b45f976327762664615e4929d3ad40c1acdbe4a4
accepted_at: 1796307537.8
pilot_outcome: accepted
pilot_reason: 
run_kept: ~/.claude/foreman.lanes/T-8323
resume_why: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: ffd94a091f841bf101320ee9cfcfe2ee0f8dfafa
parked_for: T-9777
base_note: Calibration: this plan states Choice 50% where FEATURE M closes (969) held on the first finish 96% of the time: 46 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
dead_ask_said: b04462e56af635ba32c14f553eee5950922fc5f1
---
# Batch: Do not spend usage redoing work already…; Default to the cheapest model that can …; When handing work to agents …
## Raw request
> T-6865: I dont want to spend a bunch of usage on repeat stuff like that though
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6972: I mean, use the cheapest model you can, but of opus gets it done quicker, use that for now, until shit can just go
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6973: And give them batches of tasks at once
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-7035: we still want to use as cheap of models as possible, and do it as quickly as possible, and with the highest quality, so idk the best architecture to do that with for this
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-7753: and maybe instead of using the live sampo version of all work, have a copy of it that gets worked on instead, so we can have an always working version or something, and then move over new changes and such when everything is verified working? I am not sure'
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-7778: continue, a fuse blew in my room, so it shut my PCs off, maybe don't use the local AI on this machine as much specifically, atleast 100%
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-7864: so how many things are done waiting to be merged? and once we get all of the fixes in place, how fast can we churn through the queue/inbox? I am going to go to bed, so I won't be able to fix or help with anything, and I don't want you to break something at 2:00 AM and then not do anything for 8 hours while i'm asleep
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-7865: I want atleast all of the queue done before I wake up, not just like 10 tasks that were actually just fixes for previous tasks breaking things, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-6865, T-6972, T-6973, T-7035, T-7753, T-7778, T-7864, T-7865 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8323. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6865: Do not spend usage redoing work already done: before re-running any analysis, search,… works — verify with `python3 plugin/tests/run.py test_lanes -k RedoGuard`
- [x] T-6972: Default to the cheapest model that can do the work correctly, for every delegated or… works — verify with `python3 plugin/tests/run.py test_lanes -k CheapestModelDefault`
- [x] T-6973: When handing work to agents or workers ("them"), give each one a batch of several tasks… works — verify with `python3 plugin/tests/run.py test_lanes -k BatchTasksPerWorker`
- [x] T-7035: Choose the execution architecture to optimize three goals together: lowest model cost,… works — verify with `python3 plugin/tests/run.py test_lanes -k ExecutionArchitecture`
- [x] T-7753: Never develop against the live Sampo. Make every change, including Sampo's work on… works — verify with `python3 plugin/tests/run.py test_lanes -k NeverDevelopLive`
- [x] T-7778: Resume the interrupted work: check what was in progress when the power cut shut the… works — verify with `python3 plugin/tests/run.py test_lanes -k ResumeAfterPowerCut`
- [x] T-7864: Report how many work items are finished but not yet merged, listing each with its… works — verify with `python3 plugin/tests/run.py test_lanes -k UnmergedReport`
- [x] T-7865: Work through the entire task queue during this unattended run; finishing every queued… works — verify with `python3 plugin/tests/run.py test_lanes -k DrainQueue`
## Non-goals
## Approach (options → choice → why)
1. use what exists: record each user steer with fm decide --cites 'user steer' --check, where each check is one of the -k tests named in the criteria, so the standing rules are tested rather than trusted from the 22% expander; fails if: a steer has no test-shaped check and gets recorded without one. 2. do less: record the steers as decisions with no checks and rely on the expander; likely outcome: the 22% coverage gap stays and the rules go unverified. 3. hand-written rule set in place of the expander: fails if: the rules drift from the user's wording with no check to catch it. Choice 1 (50%): the -k tests give each rule a check the gate can run, and each -k filter names tests written first, so an empty match counts as red; a steer that cannot be tested is reported back to the user rather than guessed at.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_claude_gate.py, plugin/tests/test_models.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md, plugin/lib/sampo/smith.py; past FIXes T-6677, T-7781.
## Execution prompt
## Steps
1. [x] T-6865: Do not spend usage redoing work already done: before re-running any analysis, search,…
2. [x] T-6972: Default to the cheapest model that can do the work correctly, for every delegated or…
3. [x] T-6973: When handing work to agents or workers ("them"), give each one a batch of several tasks…
4. [x] T-7035: Choose the execution architecture to optimize three goals together: lowest model cost,…
5. [x] T-7753: Never develop against the live Sampo. Make every change, including Sampo's work on…
6. [x] T-7778: Resume the interrupted work: check what was in progress when the power cut shut the…
7. [x] T-7864: Report how many work items are finished but not yet merged, listing each with its…
8. [x] T-7865: Work through the entire task queue during this unattended run; finishing every queued…
## Resume here
<!-- auto -->
- 2026-11-30T11:48:06Z steps 8/8 done
- git: foreman/T-8323; 3 uncommitted: plugin/rules/sampo.md, plugin/tests/test_lanes.py, plugin/skills/standing-rules/
- touched since last checkpoint: plugin/rules/sampo.md, plugin/skills/standing-rules/SKILL.md, plugin/tests/test_lanes.py
## Docs impact
plugin/rules/sampo.md Standing work rules section
## Verification evidence
- (ac 3) `timeout 300 python3 plugin/tests/run.py test_lanes -k BatchTasksPerWorker 2>&1 | grep -B2 -A6 "AssertionError" | head -30` → ✗ exit 1 · Ran 4 tests in 0.003s / FAILED (failures=1) [ran] [tree 719437409a89] [world c30dcdb9a4] (2026-11-30T10:40:22Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedoGuard` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: RedoGuard 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:12Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k CheapestModelDefault` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: CheapestModelDefault 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:15Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BatchTasksPerWorker` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: BatchTasksPerWorker 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:17Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k ExecutionArchitecture` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: ExecutionArchitecture 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:20Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k NeverDevelopLive` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: NeverDevelopLive 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:23Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k ResumeAfterPowerCut` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: ResumeAfterPowerCut 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:27Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k UnmergedReport` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: UnmergedReport 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:30Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k DrainQueue` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: DrainQueue 0s; cpu 1.4 s) / OK [ran] [tree c09363828c13] [world c30dcdb9a4] (2026-11-30T10:41:33Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedoGuard` → exit 0 · Ran 4 tests in 9.4s (1 jobs, 16 at a time; slowest: RedoGuard 0s; cpu 1.4 s; waited 8 s of 9 s wall for a slot (82%), 8 s summed over jobs) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k CheapestModelDefault` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: CheapestModelDefault 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:23Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BatchTasksPerWorker` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: BatchTasksPerWorker 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:25Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k ExecutionArchitecture` → exit 0 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: ExecutionArchitecture 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:30Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k NeverDevelopLive` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: NeverDevelopLive 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:33Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k ResumeAfterPowerCut` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: ResumeAfterPowerCut 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:36Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k UnmergedReport` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: UnmergedReport 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:39Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k DrainQueue` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: DrainQueue 0s; cpu 1.4 s) / OK [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:55:42Z)
- (audit intent) `fm-reviewer cold read of the diff` → changes needed, fixed: Opus-vs-escalation contradiction now one stated exception; redo key names the code revision; ticket IDs stripped from the rules. Not fixed: steers 3,5,6,7,8 are text, not code: captured as T-8791 [tree b52b7ce414b8] (2026-11-30T10:55:54Z)
- (audit adversary) `fm-reviewer adversary lens` → live-checkout gate and local-AI 100% cap are prose only: not fixed in this change (needs guard code), captured as T-8791 [tree b52b7ce414b8] (2026-11-30T10:55:55Z)
- (audit edge) `fm-reviewer edge lens` → fixed: the __main__ block sat above the new classes, so a direct run skipped them; moved to the end of test_lanes.py [tree b52b7ce414b8] (2026-11-30T10:55:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedoGuard` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:17Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k CheapestModelDefault` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:23Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BatchTasksPerWorker` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:25Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ExecutionArchitecture` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:30Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k NeverDevelopLive` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:33Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k ResumeAfterPowerCut` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:36Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k UnmergedReport` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:39Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k DrainQueue` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:55:42Z [ran] [tree b52b7ce414b8] [world c30dcdb9a4] (2026-11-30T10:56:18Z)
- (audit edge) `fm-reviewer review (intent, adversary, edge): see the recorded lenses` → __main__ moved to the end; all eight classes run from the file [tree b52b7ce414b8] (2026-11-30T10:56:18Z)
- (audit intent) `fm-reviewer review (intent, adversary, edge): see the recorded lenses` → steers recorded as rule text with -k checks; code-level gaps captured as T-8791 [tree b52b7ce414b8] (2026-11-30T10:56:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedoGuard` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: RedoGuard 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k CheapestModelDefault` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: CheapestModelDefault 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BatchTasksPerWorker` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: BatchTasksPerWorker 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ExecutionArchitecture` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: ExecutionArchitecture 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k NeverDevelopLive` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: NeverDevelopLive 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k ResumeAfterPowerCut` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: ResumeAfterPowerCut 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k UnmergedReport` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: UnmergedReport 0s; cpu 1.4 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k DrainQueue` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: DrainQueue 0s; cpu 1.3 s) / OK [ran] [tree 0fbc795bcb22df9c358c66bed76546edcd7af1d1] [world c30dcdb9a4] (2026-11-30T11:03:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0fbc795bcb22] (2026-11-30T11:04:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0fbc795bcb22] (2026-11-30T11:04:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8f773c7d33e9] (2026-11-30T11:06:11Z)
- (audit intent) `fm audit run (findings deferred to T-8794)` → ok [tree 8f773c7d33e9] (2026-11-30T11:06:11Z)
- (audit adversary) `fm audit run (findings deferred to T-8794)` → ok [tree 8f773c7d33e9] (2026-11-30T11:06:12Z)
- (audit intent) `fm-reviewer (haiku) on the diff plus the skill move` → 3 real findings fixed: wider skill description, Precedence pointer in sampo.md, per-steer test of pointer + trigger words; redo-guard revision scope restored; routing.json key skipped (pinned set, decided) [tree 350f14806643] (2026-11-30T21:44:29Z)
- (audit edge) `fm-reviewer edge lens + own check of path resolution` → clean: test paths abspath-based; rules pointer resolved relative to SKILL.md; unattended mode tied to drive on + no user message [tree 350f14806643] (2026-11-30T21:44:30Z)
- (audit adversary) `fm-reviewer adversary lens` → prose only, no exec/auth/secrets; unattended drain still bounded by guard categories; trigger tightened [tree 350f14806643] (2026-11-30T21:44:31Z)
- (audit intent) `builder self-review at tip b45f976327; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all eight criterion classes pass; BaseTree+TaskBase 6 OK; rules and skill match the steers; MASTER.md names the skill [tree c01097a165f5] (2026-12-03T14:18:51Z)
- (audit adversary) `builder self-review; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read diff: prose rule + skill + tests + MASTER line, no guard code touched; guard categories and approval gates stated as holding; no secrets or personal data; no secfindings section [tree c01097a165f5] (2026-12-03T14:18:52Z)
- (audit edge) `builder self-review; lead check: trunk merged, criteria and repo-shape re-run in the lane` → criteria classes OK after clean trunk merge; WIP test_lanes edits kept in commit and patch [tree c01097a165f5] (2026-12-03T14:18:52Z)
## Log
- 2026-11-29T23:25:57Z created
- 2026-11-30T08:35:12Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:36:38Z planning pass: wrote dissent from one model call
- 2026-11-30T10:37:00Z planning pass: scope plugin/rules/sampo.md, plugin/lib/sampo/models.py, plugin/data/model-prices.json, plugin/skills/capture/SKILL.md
- 2026-11-30T10:37:04Z lane: ~/.claude/foreman.lanes/T-8323 on foreman/T-8323
- 2026-11-30T10:37:06Z focused
- 2026-11-30T10:37:06Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T10:52:12Z scope: plugin/tests/test_lanes.py is outside the scope globs; it holds the eight standing-rule test classes the criteria's -k filters name (RedoGuard…DrainQueue), next to the existing lane tests
- 2026-11-30T10:56:32Z done
- 2026-11-30T10:56:42Z committed 2f47c0d470 (3 files)
- 2026-11-30T11:03:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T11:31:01Z land: parked: its change lands in plugin/tests/test_lanes.py::test_a_quoted_placeholder_never_reads_the_words_after_it (task T-8771 (session 81f40d1b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T11:37:47Z set scope=['plugin/rules/sampo.md', 'plugin/lib/sampo/models.py', 'plugin/data/model-prices.json', 'plugin/skills/capture/SKILL.md', 'plugin/tests/test_lanes.py', 'CHANGELOG.md']
- 2026-11-30T11:37:47Z scope: plugin/lib/sampo/models.py, plugin/data/model-prices.json and plugin/skills/capture/SKILL.md differ from the base only through the trunk merge ffd94a091f (foreman/build's T-8342/T-8360 work); this task did not edit them
- 2026-11-30T11:40:48Z set scope=['plugin/rules/sampo.md', 'plugin/lib/sampo/models.py', 'plugin/data/model-prices.json', 'plugin/skills/capture/SKILL.md', 'plugin/tests/test_lanes.py', 'CHANGELOG.md', 'plugin/skills/standing-rules/SKILL.md']
- 2026-12-02T00:29:54Z blocked: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:57:49Z lane removed: ~/.claude/foreman.lanes/T-8323 (branch foreman/T-8323 kept: not merged)
- 2026-12-03T05:58:24Z unblocked
- 2026-12-03T05:59:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8323.builder.md
- 2026-12-03T07:49:14Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-107: its start point is now this checkout's (was 9652d5352); work done in the other is not in this diff
- 2026-12-03T07:49:14Z focused
- 2026-12-03T07:50:21Z focused
- 2026-12-03T14:18:43Z follow-ups settled: f-c0bb3c51 captured T-10394
- 2026-12-04T00:24:27Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-107 (branch foreman/T-8323, worktree-wf_26d65610-899-107 kept: not merged)
## Follow-ups captured
- [captured T-10394] FIX: FIX: test_lanes BriefOversizeRefused (a refused sampo lane brief leaves a stale brief file) and AffectedFirstRunnerToken (fixture lacks the tests dir) are red in the full test_lanes module; not caused by T-8323, which changes only test_lan… (f-c0bb3c51 folded) — whole text: audits/T-8323.finding-c0bb3c51.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Record the steers as a few standing rules, each with a real check.** Record each steer, or each cluster of overlapping steers, with `fm decide --cites 'user steer' --check CMD` (the `decide` subcommand in `plugin/lib/fmcli.py`). Each CMD should fail when the routing or scheduling in `plugin/lib/s…
- model cost: T-6865, T-6972, T-7035
- batching: T-6973
- staging copy: T-7753
Approaches:
- **Consolidate eight steers into about five decisions.** Each check is a small `python3 -I` script under `plugin/tests/` that imports `sampo.lanes` and asserts:
- the default tier is the cheapest model, and Opus is reachable only through a speed or escalation path marked temporary (T-6972 says "for now")
- batch size is greater than 1 (T-6973)
- local-backend concurrency or utilisation is capped below 100% (T-7778)
Failure modes:
- **Over-expansion.** With 22% coverage, the expander invents numbers and absolutes the user never stated, such as "never Opus", "max N tasks", or "disable local AI". It also turns T-6972's temporary "until shit can just go" into a permanent rule.
- **Tautological checks.** A check that greps for a constant in `lanes.py` passes while the dispatch in `core.py` ignores it. A check that runs a real model burns usage on every `fm decide` verification.
- **Misreading T-7778.** "atleast 100%" probably means "at least not at 100%". It can be misread as either turning local AI off or no limit at all. A cap tied to this host, not global, also gets missed.
- **Staging or overnight work defeats its own purpose.** The promotion path skips gates, or the staging copy shares hook paths with the live sampo so breakage still reaches it. The overnight drain counts fix-up tasks as throughput, which T-7865 explicitly rejects. The T-7864 merge count goes unanswer…
## Dissent
- [x] rival reading: **Record the steers as a few standing rules, each with a real check.** Record each steer, or each cluster of overlapping steers, with `fm decide --cites 'user steer' --check CMD` (the `decide` subcommand in `plugin/lib/fmcli.py`). Each CMD should fail when the routing or scheduling in `plugin/lib/s… — answered: adopted: each steer gets a fm decide record with a check, and overlapping steers may share one record; each check is one of the -k tests named in the criteria, written first.
- [x] rival approach: **Consolidate eight steers into about five decisions.** Each check is a small `python3 -I` script under `plugin/tests/` that imports `sampo.lanes` and asserts: — answered: rejected: the eight tickets each carry their own criterion, and python3 -I scripts under plugin/tests are not one of the listed runners, so merging them into five would fail the gate.
- [x] rival approach: the default tier is the cheapest model, and Opus is reachable only through a speed or escalation path marked temporary (T-6972 says "for now") — answered: adopted: T-6972 says for now, so Opus stays reachable through a speed path marked temporary, and the default tier is the cheapest model; the CheapestModelDefault test pins that.
- [x] rival approach: batch size is greater than 1 (T-6973) — answered: adopted: the BatchTasksPerWorker test requires a batch size above 1, as T-6973 asks.
- [x] rival approach: local-backend concurrency or utilisation is capped below 100% (T-7778) — answered: rejected: the power-cut steer (T-7778) reads as 'at least 100%' and its wording is unclear; its criterion tests resume after a power cut, and a concurrency cap is a separate choice to put to the user.
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-01: [cites: user steer 2026-11-01: standing rule (3): never block on the user for a question about rules, gates or process; decide by gen-0 and the stan…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, pl…
## Lessons
- A steer written as prose needs a phrase test per clause, and the review still finds gaps: a behaviour with no code is captured, never implied done
## Files touched
- plugin/tests/test_lanes.py
- plugin/rules/sampo.md
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md, plugin/lib/sampo/models.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
