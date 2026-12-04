---
id: T-8123
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T17:56:20Z
updated: 2026-12-04T00:27:42Z
asked: derived
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T17:56:31Z
plan0_scope: []
run_kept: ~/.claude/foreman/.claude/worktrees/agent-af8ad51593aa176f8
parked_tip: 3aa26b04745dd69197fe5d6b58abb3bc92d59434
parked_for: T-9535
builder_model: haiku
lane_branch: worktree-wf_c55aabdf-f07-103
verify_gaps: []
pilot_for: tip:e1731b61ce3ff8ebe3edb847455a30f87274bd9f
review_tree: b549f5c13166
pilot_tip: 33b2f0f5fa33e13070cca9a5be92a61401a21570
pilot_inputs: 5b8c763da694aeba6f87116ac1a46b5053d04fb27bdb7139c334c2716ebd8191
pilot_code: c6d3dc977504
pilot_ok: []
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary after 1 fix round (sampo: refused: T-8123 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields; capability miss: `pytest` (ran `python3 -m pytest plugin/tests/test_site_build.py -k "CardsExport" -q`) is unresolved; 
pilot_done_for: 2026-12-01T15:59:43Z
pilot_done_tip: fa801ce7fdcb26233884528cc85be775ffdd2f8d
pilot_done_at: 2026-12-01T16:02:57Z
pilot_exc_tip: fa801ce7fdcb26233884528cc85be775ffdd2f8d
pilot_exc_tries: 1
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:02:57Z
dead_ask_said: 33b2f0f5fa33e13070cca9a5be92a61401a21570
deferred_to: T-9626
deferred_tree: 0d83718d68c8
pilot_gate_key: 33b2f0f5fa33e13070cca9a5be92a61401a21570|5b8c763da694aeba6f87116ac1a46b5053d04fb27bdb7139c334c2716ebd8191
builder: 2026-12-03T05:49:50Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-103
lane_started: 2026-12-03T07:24:02Z
pilot_pid: 103760
reviewed_tip: b019969b53006de0f188e45da035a716ebe3677a
ptier: small
ptier_why: claimed S
accepted_tip: b019969b53006de0f188e45da035a716ebe3677a
accepted_at: 1796344062.2
---
# FIX: review round 2 of T-3100: the cards export refuses a store with no readable card, the grid rule is tied to the store's, and the CLI test names what it checks
## Raw request
> FIX: review round 2 of T-3100: the cards export refuses a store with no readable card, the grid rule is tied to the store's, and the CLI test names what it checks
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the CLI refuses an empty or all-corrupt store and keeps every shard — verify with `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] guard on rows(), GRID constant tied to smallcards._NAME by a test, rename the CLI test
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → ✗ exit 1 · Ran 8 tests in 12.760s / FAILED (failures=1) [ran] [tree bcdc5f1d630f] [world c30dcdb9a4] (2026-12-01T15:55:34Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 8 tests in 16.464s / OK [ran] [tree d2929e49b807] [world c30dcdb9a4] (2026-12-01T15:56:28Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 8 tests in 16.464s / OK [ran] [tree d2929e49b807] [world c30dcdb9a4] (2026-12-01T15:56:28Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 8 tests in 9.834s / OK [ran] [tree d2929e49b807831db8519508b974a24ed84cd90b] [world c30dcdb9a4] (2026-12-01T15:59:54Z)
- (audit intent) `fm audit run (findings deferred to T-9626)` → ok [tree 0d83718d68c8] (2026-12-01T18:26:49Z)
- (audit adversary) `fm audit run (findings deferred to T-9626)` → ok [tree 0d83718d68c8] (2026-12-01T18:26:51Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 10.112s / OK [ran] [tree 3a1fdcfaf992] [world c30dcdb9a4] (2026-12-01T18:53:02Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 11.595s / OK [ran] [tree 3a1fdcfaf992] [world c30dcdb9a4] (2026-12-01T18:53:43Z)
- `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → ✗ exit 1 · Ran 7 tests in 21.467s / FAILED (failures=1, errors=2) (start tree + this task's tests) [ran] [tree 3a1fdcfaf992] [world c30dcdb9a4] (2026-12-01T18:54:22Z)
- `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 10.528s / OK [ran] [tree 3a1fdcfaf992] [world c30dcdb9a4] (2026-12-01T18:54:22Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 9.797s / OK [ran] [tree 8849d6ab0e0d] [world c30dcdb9a4] (2026-12-01T18:58:04Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 9.841s / OK [ran] [tree 8849d6ab0e0d] [world c30dcdb9a4] (2026-12-01T18:58:15Z)
- (audit self) `fm-reviewer haiku pass` → 2 real findings fixed test-first (manifest with no grids, shard test); WRITER_ECHO + kit test scope deferred to T-9626 [tree 8849d6ab0e0d] (2026-12-01T18:58:46Z)
- (audit intent) `fm-reviewer haiku pass` → asked items met; out-of-request trap filter deferred to T-9626 [tree 8849d6ab0e0d] (2026-12-01T18:58:46Z)
- (audit adversary) `fm-reviewer haiku pass` → grid drop at equal total, 1e400 count, gridless manifest, --shrnk: each refused and tested [tree 8849d6ab0e0d] (2026-12-01T18:58:47Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport 2>&1 | tail -40` → exit 0 · Ran 7 tests in 21.579s / OK [ran] [tree 8849d6ab0e0d] [world c30dcdb9a4] (2026-12-02T00:33:55Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 18.029s / OK [ran] [tree b549f5c13166] [world c30dcdb9a4] (2026-12-02T00:37:57Z)
- (audit intent) `sampo:fm-reviewer a6f448caa8c96cc4f` → approve with nits, 1 finding [tree b549f5c13166] (2026-12-02T00:42:16Z)
- (audit adversary) `sampo:fm-reviewer a6f448caa8c96cc4f` → approve with nits, 2 findings [tree b549f5c13166] (2026-12-02T00:42:16Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport 2>&1 | tail -15` → ✗ exit 1 · Ran 7 tests in 18.883s / FAILED (failures=1) [ran] [tree df2a974e0d5e] [world c30dcdb9a4] (2026-12-02T00:42:53Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 7 tests in 15.817s / OK [ran] [tree 20a815631447] [world c30dcdb9a4] (2026-12-02T00:44:26Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → ✗ exit 1 · Ran 7 tests in 184.855s / FAILED (errors=1) [ran] [tree 0ea0e6bf0ae1] [world c30dcdb9a4] (2026-12-03T07:27:45Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → ✗ exit 1 · Ran 9 tests in 7.700s / FAILED (failures=1) [ran] [tree fdbe270cdc4b] [world c30dcdb9a4] (2026-12-03T07:39:28Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport` → exit 0 · Ran 9 tests in 7.611s / OK [ran] [tree bd3bf1ff3c58] [world c30dcdb9a4] (2026-12-03T07:40:14Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-103 && nice -n 15 python3 -m unittest discover -s plugin/tests -p test_site_build.py -k CardsExport 2>&1 | tail -15` → exit 0 · Ran 9 tests in 2.406s / OK [ran] [tree 0495cf5874a2] [world c30dcdb9a4] (2026-12-03T14:15:05Z)
- (step 1) `nice -n 15 python3 -m pytest plugin/tests/test_site_build.py -k "CardsExport" -q` → exit 0 · .........                                                                [100%] / 9 passed, 46 deselected in 2.53s [ran] [tree 0495cf5874a2] [world c30dcdb9a4] (2026-12-03T14:15:35Z)
- (step 1) `python3 -m pytest plugin/tests/test_site_build.py -k "CardsExport" -q` → exit 0 · .........                                                                [100%] / 9 passed, 46 deselected in 1.96s [ran] [tree 0495cf5874a2] [world c30dcdb9a4] (2026-12-03T14:15:41Z)
- (step 1) `python3 -m pytest plugin/tests/test_small_cards.py -k "FillToThirtyThousand" -q` → exit 0 · ..                                                                       [100%] / 2 passed, 75 deselected in 0.34s [ran] [tree 0495cf5874a2] [world c30dcdb9a4] (2026-12-03T14:15:43Z)
- (audit intent) `builder self-review at tip b019969b53; lead check: trunk merged, criteria and repo-shape re-run in the lane` → unittest test_site_build -k CardsExport: 9 tests OK; pytest same 9 OK; intent: CLI refuses empty/all-corrupt store via cards_guard, keeps shards, grid rule GRID_NAME tied to store's [tree 0495cf5874a2] (2026-12-03T14:15:54Z)
- (audit adversary) `builder self-review at tip b019969b53; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read site/build.py diff; grid name regex-bounded so never a path, flags/empty folder refused, RecursionError handled; no guard code touched; no secfindings for T-8123 [tree 0495cf5874a2] (2026-12-03T14:15:54Z)
- (audit edge) `builder self-review at tip b019969b53; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: empty/all-corrupt store, deeply nested manifest, v1 manifest, mistyped flag covered by CardsExport tests (9 OK) [tree 0495cf5874a2] (2026-12-03T14:15:54Z)
- (audit intent) `builder self-review at tip b019969b53; lead check: trunk merged, criteria and repo-shape re-run in the lane` → unittest test_site_build -k CardsExport: 9 OK; run.py test_docs test_left_out test_fast_equiv: 164 tests OK; intent: --cards refuses empty or all-corrupt store, keeps shards, grid rule tied to store's [tree 0495cf5874a2] (2026-12-04T00:27:32Z)
- (audit adversary) `builder self-review at tip b019969b53; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read site/build.py diff; GRID_NAME regex-bounded so never a path, flags and empty folder refused, RecursionError handled; no guard code touched; no secfindings for T-8123 [tree 0495cf5874a2] (2026-12-04T00:27:33Z)
## Log
- 2026-11-29T17:56:20Z created
- 2026-11-29T17:56:31Z focused
- 2026-11-29T17:56:31Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T17:56:44Z focused
- 2026-11-30T00:13:29Z land --merged: left active: its lane has uncommitted work (lugin/tests/test_site_build.py and more): commit it or remove it, nothing is discarded
- 2026-11-30T17:10:42Z blocked: its builder stopped with nothing running in its lane for 23.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T15:53:16Z builder stopped: lane ~/.claude/foreman.lanes/T-3100 removed, work kept on foreman/T-3100
- 2026-12-01T15:53:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8123.builder.md
- 2026-12-01T15:54:35Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-af8ad51593aa176f8: its start point is now this checkout's (was ea44913a2); work done in the other is not in this diff
- 2026-12-01T15:54:35Z focused
- 2026-12-01T15:54:44Z focused
- 2026-12-01T16:02:57Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T17:00:22Z blocked: the lane pilot asked for changes (intent, adversary after 1 fix round) and nothing took them up; open findings: +5 more findings (sampo task show T-8123); its andon: # ANDON: T-8123 fix round 1 blocked on a lease (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary after 1 fix round (1 fix round s (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T17:58:58Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-01T18:51:24Z focused
- 2026-12-02T11:12:18Z blocked: T-8123 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T18:28:16Z (?); attempt 2 at 2026-12-02T00:30:51Z (?)
- 2026-12-03T05:46:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af8ad51593aa176f8 (branch worktree-agent-af8ad51593aa176f8 kept: not merged)
- 2026-12-03T05:47:35Z unblocked
- 2026-12-03T05:49:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8123.builder.md
- 2026-12-03T07:22:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-103: its start point is now this checkout's (was f2316e74e); work done in the other is not in this diff
- 2026-12-03T07:22:09Z focused
- 2026-12-03T07:22:48Z focused
- 2026-12-03T14:15:46Z follow-ups settled: f-8f3e7601 x
- 2026-12-03T14:15:47Z follow-ups settled: f-b807ac2c x
## Follow-ups captured
- [x] FIX: cards_guard lets a pre-v2 manifest (cards[] only, no count or grids) pass a truncated store; export then removes its shards (T-8123 review, adversary LOW) (f-8f3e7601 folded)
- [x] FIX: export_cards json.load on a deeply nested manifest raises RecursionError, outside its except tuple (T-8123 review) (f-b807ac2c folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-3100 [FEATURE L, done, 4 steps] Card library at scale: tens of thousands of cards on every kind of work, browsable on the main site, each UI card with a rendered examp…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- decision 2026-11-29: [confidence: 85%] T-3100: step 4 adds no cards: the store already holds 30,024 kept across ten grids, so no further writer calls; the committed expo…
- similar finished tasks took 2–4 steps
## Close fields
TITLE: The cards export refuses a store that lost cards in any grid (T-8123)
CHANGELOG: site/build.py --cards refuses a store with no readable card, or fewer cards in any grid than the last export (--shrink when the loss is meant), and a mistyped flag (T-8123)
