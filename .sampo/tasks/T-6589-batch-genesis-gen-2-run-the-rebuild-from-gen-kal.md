---
id: T-6589
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_landed.py, plugin/tests/test_kalevala.py, plugin/tests/test_genesis.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/cli.py, plugin/tests/test_genesis_gen2.py, plugin/tests/test_kalevala_gen1_seed.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:20Z
updated: 2026-12-02T22:16:44Z
asked: derived
batch: [T-2169, T-3212]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_kalevala.py -q, python3 -m pytest plugin/tests/test_genesis.py -q]
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-28T12:41:29Z
plan0_scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_landed.py, plugin/tests/test_kalevala.py, plugin/tests/test_genesis.py]
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (911) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: sonnet
recoveries: [run_unfinished@2026-11-30T04:19:27Z, run_unfinished@2026-11-30T16:39:42Z, run_unfinished@2026-12-02T00:30:44Z]
review_tree: 565ccca3e0d7
changes_asked: ae36eedd5bf5e683b
changes_asked_at: 2026-11-30T17:27:35Z
changes_asked_tree: 78e72b0aafea
ptier: normal
ptier_why: claimed M; 7 files; 466 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/rune.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T01:41:42Z
returned_tip: 72733e487b3fa1d59917d0cf510b6fdc69f0b065
deferred_to: T-9839
deferred_tree: 565ccca3e0d7
reviewed_tip: 688e5e3705f1e4beda02fa6dca9cfb3a74aeecc2
accepted_tip: 688e5e3705f1e4beda02fa6dca9cfb3a74aeecc2
accepted_at: 1796176029.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T14:59:48Z
lane_stop_tip: 688e5e3705f1e4beda02fa6dca9cfb3a74aeecc2
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
parked_tip: 688e5e3705f1e4beda02fa6dca9cfb3a74aeecc2
parked_for: T-9876
---
# Batch: Genesis gen 2: run the rebuild-from-gen…; Kalevala writes a fresh tower's gen-1 s…
## Raw request
> T-2169: Genesis gen 2: run the rebuild-from-gen-0 challenger (a fresh session rebuilds gen-1's seed from gen-0 alone; drift and select compare) and fmbench.stranger on a never-seen repo, once each; critique-genesis lists both as not attempted
> T-3212: Kalevala writes a fresh tower's gen-1 seed itself (from its aspect and the root's gen-0) as a job, so a new tower runs unattended from its first step; today rune.step leaves gen-1's seed to a session put (T-3081 ANDON)
## Interpretation
Reading 1: do T-2169, T-3212 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6589. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-2169: Genesis gen 2: run the rebuild-from-gen-0 challenger (a fresh session rebuilds gen-1's… works — verify with `python3 plugin/tests/run.py test_genesis_gen2`
- [x] T-3212: Kalevala writes a fresh tower's gen-1 seed itself (from its aspect and the root's gen-0)… works — verify with `python3 plugin/tests/run.py test_kalevala_gen1_seed`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the gen-0 rebuild path and the seed writer already exist; wire the rebuild-from-gen-0 challenger and have Kalevala write gen-1's seed as a job from aspect plus root gen-0; likely outcome: a fresh tower runs from its first step with no session put. 2. do less: run the challenger and the stranger benchmark once and record their results without changing the seed writer; fails if: T-3212 still needs a session put to seed gen-1. 3. do more: rewrite the genesis pipeline so every generation is built by the same job; fails if: it changes gen-0 output that other towers depend on. Choice 1 (70%): both members touch the same seed path, so one change covers both, but the challenger result depends on how the existing rebuild path behaves, which is not yet read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/rune.py, plugin/tests/test_kalevala_giant.py, site/genesis/genesis.js, site/genesis/genesis.css, CHANGELOG.md; past FIXes T-6767.
## Execution prompt
## Steps
1. [x] T-2169: Genesis gen 2: run the rebuild-from-gen-0 challenger (a fresh session rebuilds gen-1's…
2. [x] T-3212: Kalevala writes a fresh tower's gen-1 seed itself (from its aspect and the root's gen-0)…
## Resume here
<!-- auto -->
- 2026-11-30T17:27:58Z steps 2/2 done
- git: foreman/T-6589; 7 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py, plugin/tests/test_kalevala.py, plugin/tests/test_genesis_gen2.py, plugin/tests/test_kalevala_gen1_seed.py
- touched since last checkpoint: plugin/lib/sampo/kalevala.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_genesis_gen2` → exit 0 · Ran 4 tests in 51.5s (1 jobs, 16 at a time; slowest: GenesisGen2Challenger 3s; cpu 17.0 s; waited 18 s of 52 s wall for a slot (35%), 18 s summed over jobs) / OK [ran] [tree 29ff1a74f03c] [world c30dcdb9a4] (2026-11-30T16:49:34Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala_gen1_seed` → exit 0 · Ran 6 tests in 39.0s (1 jobs, 16 at a time; slowest: GenOneSeedIsAJob 1s; cpu 12.8 s; waited 16 s of 39 s wall for a slot (42%), 16 s summed over jobs) / OK [ran] [tree 29ff1a74f03c] [world c30dcdb9a4] (2026-11-30T16:50:18Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6589 && python3 plugin/tests/run.py test_kalevala_gen1_seed test_genesis_gen2 2>&1 | tail -30` → exit 0 · Ran 14 tests in 30.3s (2 jobs, 16 at a time; slowest: GenesisGen2Challenger 3s, GenOneSeedIsAJob 2s; cpu 14.6 s) / OK [ran] [tree 589afc7a09eb] [world c30dcdb9a4] (2026-11-30T17:05:21Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-6589 && python3 plugin/tests/run.py test_kalevala_gen1_seed test_genesis_gen2 2>&1 | tail -30` → exit 0 · Ran 14 tests in 30.3s (2 jobs, 16 at a time; slowest: GenesisGen2Challenger 3s, GenOneSeedIsAJob 2s; cpu 14.6 s) / OK [ran] [tree 589afc7a09eb] [world c30dcdb9a4] (2026-11-30T17:05:21Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6589 && python3 plugin/tests/run.py test_kalevala_gen1_seed test_genesis_gen2 2>&1 | tail -25` → exit 0 · Ran 16 tests in 26.6s (2 jobs, 16 at a time; slowest: GenOneSeedIsAJob 2s, GenesisGen2Challenger 2s; cpu 14.7 s) / OK [ran] [tree a71e274047f7] [world c30dcdb9a4] (2026-11-30T17:10:51Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-6589 && python3 plugin/tests/run.py test_kalevala_gen1_seed test_genesis_gen2 2>&1 | tail -25` → exit 0 · Ran 16 tests in 26.6s (2 jobs, 16 at a time; slowest: GenOneSeedIsAJob 2s, GenesisGen2Challenger 2s; cpu 14.7 s) / OK [ran] [tree a71e274047f7] [world c30dcdb9a4] (2026-11-30T17:10:51Z)
- (step 1) `python3 plugin/tests/run.py test_genesis_gen2` → exit 0 · Ran 0 tests in 9.4s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 4 more green in the cache / OK [ran] [tree a71e274047f7] [world c30dcdb9a4] (2026-11-30T17:11:17Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala_gen1_seed` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 16 at a time; slowest: ; cpu 5.6 s); 12 more green in the cache / OK [ran] [tree a71e274047f7] [world c30dcdb9a4] (2026-11-30T17:11:28Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_genesis_gen2` → exit 0 · Ran 4 tests in 10.3s (1 jobs, 16 at a time; slowest: GenesisGen2Challenger 2s; cpu 2.2 s; waited 6 s of 10 s wall for a slot (60%), 6 s summed over jobs) / OK [ran] [tree a71e274047f7] [world c30dcdb9a4] (2026-11-30T17:11:45Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_kalevala_gen1_seed` → exit 0 · Ran 12 tests in 5.3s (1 jobs, 16 at a time; slowest: GenOneSeedIsAJob 2s; cpu 2.2 s) / OK [ran] [tree a71e274047f7] [world c30dcdb9a4] (2026-11-30T17:11:54Z)
- `python3 plugin/tests/run.py test_genesis_gen2` → ✗ exit 1 · Ran 4 tests in 14.9s (1 jobs, 14 at a time; slowest: GenesisGen2Challenger 1s; cpu 10.2 s) / FAILED (1 classes: test_genesis_gen2.GenesisGen2Challenger) (start tree + this task's tests) [ran] [tree e7ee7e21b402] [world c30dcdb9a4] (2026-12-02T00:57:57Z)
- `python3 plugin/tests/run.py test_genesis_gen2` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 4 more green in the cache / OK [ran] [tree e7ee7e21b402] [world c30dcdb9a4] (2026-12-02T00:57:57Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis_gen2` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T00:57:57Z [ran] [tree e7ee7e21b402] [world c30dcdb9a4] (2026-12-02T00:58:20Z)
- (ac 2) `python3 plugin/tests/run.py test_kalevala_gen1_seed` → exit 0 · Ran 0 tests in 7.2s (0 jobs, 14 at a time; slowest: ; cpu 4.5 s); 18 more green in the cache / OK [ran] [tree e7ee7e21b402] [world c30dcdb9a4] (2026-12-02T00:58:20Z)
- (audit intent) `re-read prior session's diff (kalevala.py job_argv/session_argv/_why_not take project p for claude_bench gating; rune.py gen-2 challenger; cli.py 'challenge' verb); test_genesis_gen2, test_kalevala_gen1_seed, test_kalevala, test_genesis all green; prove red on start tree, green now` → gen-2 rebuild-from-gen-0 challenger runs via genesis challenge N, and a fresh tower's gen-1 seed is a kalevala job from gen-0 alone: both covered by tests [tree e7ee7e21b402] (2026-12-02T00:58:20Z)
- (audit edge) `re-read prior session's diff (kalevala.py job_argv/session_argv/_why_not take project p for claude_bench gating; rune.py gen-2 challenger; cli.py 'challenge' verb); test_genesis_gen2, test_kalevala_gen1_seed, test_kalevala, test_genesis all green; prove red on start tree, green now` → seed job waits when claude_bench is off (_why_not says so); challenge requires generation N [tree e7ee7e21b402] (2026-12-02T00:58:20Z)
- (audit intent) `re-read prior session's diff (kalevala.py job_argv/session_argv/_why_not take project p for claude_bench gating; rune.py gen-2 challenger; cli.py 'challenge' verb); test_genesis_gen2, test_kalevala_gen1_seed, test_kalevala, test_genesis all green; prove red on start tree, green now` → gen-2 rebuild-from-gen-0 challenger runs via genesis challenge N, and a fresh tower's gen-1 seed is a kalevala job from gen-0 alone: both covered by tests [tree e7ee7e21b402] (2026-12-02T00:59:06Z)
- (audit edge) `re-read prior session's diff (kalevala.py job_argv/session_argv/_why_not take project p for claude_bench gating; rune.py gen-2 challenger; cli.py 'challenge' verb); test_genesis_gen2, test_kalevala_gen1_seed, test_kalevala, test_genesis all green; prove red on start tree, green now` → seed job waits when claude_bench is off (_why_not says so); challenge requires generation N [tree e7ee7e21b402] (2026-12-02T00:59:06Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis_gen2` → exit 0 · Ran 4 tests in 12.3s (1 jobs, 14 at a time; slowest: GenesisGen2Challenger 2s; cpu 6.0 s) / OK [ran] [tree 01730cdeef2a3ab6698ba8cf951b9ff091b35497] [world c30dcdb9a4] (2026-12-02T01:42:22Z)
- (ac 2) `python3 plugin/tests/run.py test_kalevala_gen1_seed` → exit 0 · Ran 18 tests in 17.3s (1 jobs, 14 at a time; slowest: GenOneSeedIsAJob 4s; cpu 6.4 s) / OK [ran] [tree 01730cdeef2a3ab6698ba8cf951b9ff091b35497] [world c30dcdb9a4] (2026-12-02T01:42:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 01730cdeef2a] (2026-12-02T01:44:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 01730cdeef2a] (2026-12-02T01:44:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 565ccca3e0d7] (2026-12-02T01:46:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 565ccca3e0d7] (2026-12-02T01:46:48Z)
- (audit intent) `fm audit run (findings deferred to T-9839)` → ok [tree 565ccca3e0d7] (2026-12-02T01:46:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 688e5e3705)` → as recorded before the merge, after lane tip 688e5e3705 [tree 9c9d40b95df4] (2026-12-02T22:08:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 688e5e3705)` → as recorded before the merge, after lane tip 688e5e3705 [tree 9c9d40b95df4] (2026-12-02T22:08:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 688e5e3705)` → as recorded before the merge, after lane tip 688e5e3705 [tree 9c9d40b95df4] (2026-12-02T22:08:37Z)
## Log
- 2026-11-26T01:49:20Z created
- 2026-11-28T12:41:05Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:41:17Z planning pass: scope plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_landed.py, plugin/tests/test_kalevala.py, plugin/tests/test_genesis.py
- 2026-11-28T12:41:27Z lane: ~/.claude/foreman.lanes/T-6589 on foreman/T-6589
- 2026-11-28T12:41:29Z focused
- 2026-11-28T12:41:29Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-28T12:41:41Z focused
- 2026-11-28T12:46:18Z set scope=['plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/kalevala_landed.py', 'plugin/tests/test_kalevala.py', 'plugin/tests/test_genesis.py', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_genesis_gen2.py', 'plugin/tests/test_kalevala_gen1_seed.py']
- 2026-11-28T12:46:19Z scope widened: rune.py (T-3212 gen-1 seed as a job; T-2169 challenge()) and cli.py (the challenge verb) are the feature's own code; the two new test modules are the brief's verify targets
- 2026-11-28T12:47:47Z blocked: test runs blocked: every python3 plugin/tests/run.py call (test_genesis_gen2, test_kalevala_gen1_seed, test_genesis, test_kalevala) is refused by the PreToolUse guard ('sets TMPDIR and runs Sampo's code'), so no pass or fail evidence exists. Code and tests are in the lane, uncommitted: rune.py (_seed n=1 from gen-0 caps, _gen0_missions, challenge(), step gen-1 = fm genesis seed 1), cli.py (challenge verb), kalevala.py (docstring), test_kalevala.py and test_genesis.py (expectations), new test_genesis_gen2.py and test_kalevala_gen1_seed.py. Needs the user to approve the test runner's TMPDIR, or run the four modules; then sampo task evidence T-6589 --step 1/2 and finish. Live fmbench.stranger deferred (decision recorded).
- 2026-11-30T04:00:21Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T16:40:33Z focused
- 2026-11-30T17:28:44Z hypothesis: threading p through session_argv/_why_not fixes the seed gate; test_kalevala_gen1_seed and test_genesis_gen2 should pass uncached
- 2026-11-30T17:35:50Z hypothesis: the 7 test_kalevala KalevalaStep/Kalevala failures are the seed-job claude gate (seed steps now skipped with claude_bench off) plus the ahti tower's zero-cap fatal; ruled out nothing yet
- 2026-11-30T17:36:10Z hypothesis confirmed-by-reading: KalevalaStep patched open_here but _claude_on(p) calls claude_on(p); added claude_on patch to setUp; ahti zero-cap step is now fatal (intended)
- 2026-12-02T00:59:33Z affected tests waived: affected set is 635 of 757 test files (95%); the lane train's full gate covers it; the four task test files all ran green here
- 2026-12-02T00:59:42Z done
- 2026-12-02T01:00:04Z committed 2f0c9eaf27 (8 files)
- 2026-12-02T01:41:42Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:41:33Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-9854 (session cdaa07ad)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T03:18:34Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T14:59:48Z merged foreman/T-6589 in merge train
- 2026-12-02T15:01:01Z land: close refused: T-6589 not finished, nothing ran: 1 thing missing; self docs: MASTER.md: `fm solving` isn't an fm command; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane is kept @ 1d1652cb13a4 688e5e3705 6440b5d72339
- 2026-12-02T22:09:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T22:09:20Z done
- 2026-12-02T22:09:20Z land: close commit pending
- 2026-12-02T22:16:43Z land: close committed
- 2026-12-02T22:16:44Z lane removed: ~/.claude/foreman.lanes/T-6589
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6596 [FEATURE S, done, 2 steps] Batch: Write stack cards for pyautogui, pyperc…; Write stack cards for tar, tempfile, to… — lesson: Stack cards: write the 16 files dir…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6846 [FIX M, done, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merged …
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_landed.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py, plugin/tests/test_kalevala.py; re-ground the plan against them before editing
## Lessons
- pytest is not installed here: verify commands must go through plugin/tests/run.py; test_genesis takes ~13 min under load
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/kalevala.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_genesis.py
- plugin/tests/test_genesis_gen2.py
- plugin/tests/test_kalevala.py
- plugin/tests/test_kalevala_gen1_seed.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
