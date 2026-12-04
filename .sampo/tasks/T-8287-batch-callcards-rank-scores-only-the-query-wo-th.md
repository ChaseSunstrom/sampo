---
id: T-8287
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_rank.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:16Z
updated: 2026-12-04T00:54:41Z
asked: derived
batch: [T-4958, T-7518]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_callcards, python3 plugin/tests/run.py test_rank]
lane_branch: worktree-wf_26d65610-899-106
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T11:12:10Z
plan0_scope: [plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_rank.py]
builder_model: haiku
review_tree: b927d8752a64
run_kept: ~/.claude/foreman.lanes/T-8287
resume_why: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
parked_for: T-9774
builder: 2026-12-03T05:57:26Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-106
base_note: Calibration: this plan states Choice 60% where FIX M closes (506) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T07:49:23Z
reviewed_tip: aa4212cdb414dc6614164e3584b4e203fd737179
ptier: small
ptier_why: M, 3 file(s), 71 changed lines, linked tests
accepted_tip: aa4212cdb414dc6614164e3584b4e203fd737179
accepted_at: 1796345681.3
hold_started: aa4212cdb414dc6614164e3584b4e203fd737179:52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Batch: callcards.rank scores only the query wo…; The calling-card ranker scores shared g…
## Raw request
> T-4958: callcards.rank scores only the query words some card knows, so one shared common word ('fix', 'file', 'bug') lifts a long request over LEXICAL_FLOOR (0.1501 seen for 'bug loop' against pick-function): pick offers a card that doesn't fit and files no miss; weigh the unknown words into the query norm or use the embedding ranker
> T-7518: FIX: the calling-card ranker scores shared generic words (module, test, Python) above the lexical floor, so builder briefs name off-task cards: py-unused-imports for a briefs-name-line-ranges task, 3 of 4 named cards in T-5762/T-5965/T-5985/T-6027. Test first: the T-5965 title must not rank py-unused-imports first; py-outline must rank in its top 3.
## Interpretation
Reading 1: do T-4958, T-7518 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8287. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4958: callcards.rank scores only the query words some card knows, so one shared common word… works — verify with `python3 plugin/tests/run.py test_callcards -k shared_word`
- [ ] T-7518: The calling-card ranker scores shared generic words (module, test, Python) above the… works — verify with `python3 plugin/tests/run.py test_callcards -k generic_words`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the embedding ranker already in callcards; fails if: it is not loaded in the test environment and the ranker falls back to lexical scoring. 2. do less: weigh the unknown query words into the query norm only; likely outcome: T-4958 is fixed but shared generic words still lift some weak matches over the floor, so T-7518 stays open. 3. weigh the unknown words into the norm and add a stoplist of generic words; fails if: a real card keyword is on the stoplist and stops matching. Choice 3 (60%): T-4958 is a norm problem and T-7518 is a generic-word problem, so only the combination closes both members.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/tests/test_lanes.py, plugin/lib/sampo/redfirst.py, MASTER.md; past FIXes T-5813.
## Execution prompt
## Steps
1. [x] T-4958: callcards.rank scores only the query words some card knows, so one shared common word…
2. [x] T-7518: The calling-card ranker scores shared generic words (module, test, Python) above the…
## Resume here
<!-- auto -->
- 2026-11-30T11:27:20Z steps 2/2 done
- git: foreman/T-8287; 3 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py
## Docs impact
## Verification evidence
- (ac 2) `cd ~/.claude/foreman.lanes/T-8287; timeout 600 python3 plugin/tests/run.py test_callcards -k generic_words 2>&1 | grep -A3 "AssertionError\|^OK\|FAILED" | head -20` → ✗ exit 1 · -- / FAILED (1 classes: test_callcards.RankWords) [ran] [tree a79499c5b87e] [world c30dcdb9a4] (2026-11-30T11:15:07Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k shared_word` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: RankWords 0s; cpu 1.4 s) / OK [ran] [tree d851a603d3ca] [world c30dcdb9a4] (2026-11-30T11:20:27Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k generic_words` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: RankWords 0s; cpu 1.4 s) / OK [ran] [tree d851a603d3ca] [world c30dcdb9a4] (2026-11-30T11:20:30Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k shared_word` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: RankWords 0s; cpu 1.6 s; waited 9 s of 13 s wall for a slot (73%), 9 s summed over jobs) / OK [ran] [tree b927d8752a64] [world c30dcdb9a4] (2026-11-30T21:32:43Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k generic_words` → exit 0 · Ran 2 tests in 24.5s (1 jobs, 16 at a time; slowest: RankWords 1s; cpu 1.7 s; waited 20 s of 25 s wall for a slot (82%), 20 s summed over jobs) / OK [ran] [tree b927d8752a64] [world c30dcdb9a4] (2026-11-30T21:33:10Z)
- `nice -n 15 python3 plugin/tests/run.py test_callcards -k generic_words` → ✗ exit 1 · Ran 3 tests in 14.3s (1 jobs, 16 at a time; slowest: RankWords 1s; cpu 7.5 s) / FAILED (1 classes: test_callcards.RankWords) (start tree + this task's tests) [ran] [tree fd86f4ad2c49] [world c30dcdb9a4] (2026-12-03T14:16:50Z)
- `nice -n 15 python3 plugin/tests/run.py test_callcards -k generic_words` → exit 0 · Ran 3 tests in 8.2s (1 jobs, 16 at a time; slowest: RankWords 1s; cpu 1.7 s) / OK [ran] [tree fd86f4ad2c49] [world c30dcdb9a4] (2026-12-03T14:16:50Z)
- (audit intent) `builder self-review at tip 984a5c8d5d; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_callcards -k shared_word OK (1 test); -k generic_words OK (3 tests); task prove red on start tree, green now [tree fd86f4ad2c49] (2026-12-03T14:16:57Z)
- (audit adversary) `builder self-review at tip 984a5c8d5d; lead check: trunk merged, criteria re-run in the lane` → adversary: read callcards.py diff; pure ranking math over local card text, no exec, auth, secrets, or file writes; no secfindings section for T-8287 [tree fd86f4ad2c49] (2026-12-03T14:16:58Z)
- (audit edge) `builder self-review at tip 984a5c8d5d; lead check: trunk merged, criteria re-run in the lane` → edge: empty query gives qn 1.0 (or-1.0 kept), all-unknown query scores 0 for every card so falls under the floor; criteria tests pass [tree fd86f4ad2c49] (2026-12-03T14:16:58Z)
- (audit intent) `builder self-review at tip aa4212cdb4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_callcards -k shared_word 1 OK, -k generic_words 3 OK; test_docs test_left_out test_fast_equiv green after map line 37 moved to its own bullet (was 2172 chars, MapShards red); two fast-build tests flaky under load, green with --deadline 500 [tree fb3f43568847] (2026-12-04T00:54:23Z)
- (audit adversary) `builder self-review at tip aa4212cdb4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read callcards.py diff: ranking tokens only, no exec, file, guard or secret path touched; no secfindings for T-8287 [tree fb3f43568847] (2026-12-04T00:54:24Z)
- (audit edge) `builder self-review at tip aa4212cdb4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → empty/all-unknown query: qn falls back to 1.0 (no div by zero); stoplist keeps 'never'; generic cutoff max(5, cards//4); real-deck reach hit@1 0.661, none unreached per builder note [tree fb3f43568847] (2026-12-04T00:54:26Z)
## Log
- 2026-11-29T23:25:16Z created
- 2026-11-30T02:54:08Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:54:24Z planning pass: scope plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_rank.py
- 2026-11-30T11:12:08Z lane: ~/.claude/foreman.lanes/T-8287 on foreman/T-8287
- 2026-11-30T11:12:10Z focused
- 2026-11-30T11:12:10Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T11:18:22Z hypothesis: T-4958 is the unknown-word norm (UNKNOWN_WEIGHT 0.5) and T-7518 is the generic-word drop (GENERIC_SHARE 7) plus function words in _STOP; rules out the card-norm alone (py-unused-imports wins on 'symbol'/'never' until the function-word stoplist) — testing now
- 2026-11-30T11:22:49Z scope: docs/map/files-lib-4.md — the pick scoring line now names UNKNOWN_WEIGHT and GENERIC_SHARE (docs impact of T-4958/T-7518)
- 2026-11-30T11:22:50Z hypothesis result: unknown words at 0.5 weight and generic words over max(5, cards/7) fix T-4958 and T-7518; reach hit1 0.649 hit3 0.805 vs 0.656/0.829 before (the cost of the unknown weight); T-5965 title ranks py-outline first
- 2026-11-30T21:41:52Z hypothesis result: review found md-anchor-slugs + py-long-functions unreached; cause: GENERIC_SHARE 7 dropped content words (function df 23, markdown df 19 of 136) and 'too' counted as an unknown word. GENERIC_SHARE 4 + 'too' stoplisted: reach hit1 0.661 hit3 0.824, none unreached (was 0.656/0.829/none on trunk); unknown weight 0.25-0.5 all reach every card, 0.5 kept for the T-4958 margin; excluding numbers from the penalty changed nothing (reverted)
- 2026-11-30T21:42:42Z scope: docs/map/files-lib-4.md documents the ranker constants (UNKNOWN_WEIGHT, GENERIC_SHARE); synced with the code
- 2026-12-02T00:29:44Z blocked: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:52:48Z lane removed: ~/.claude/foreman.lanes/T-8287 (branch foreman/T-8287 kept: not merged)
- 2026-12-03T05:54:52Z unblocked
- 2026-12-03T05:57:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8287.builder.md
- 2026-12-03T07:43:35Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-106: its start point is now this checkout's (was 735d467bf); work done in the other is not in this diff
- 2026-12-03T07:43:35Z focused
- 2026-12-03T07:48:48Z focused
- 2026-12-04T00:52:42Z scope: docs/map/files-lib-4.md carries the map bullet for the ranking change; the repo-shape docs class requires it and its line must stay under 2000 characters
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_callcards.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py; re-ground the plan against them before editing
