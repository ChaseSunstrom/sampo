---
id: T-5969
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py]
depends_on: []
source: discovered
created: 2026-11-22T20:09:09Z
updated: 2026-12-01T07:40:38Z
asked: derived
builder_model: sonnet
base: e93ef8e3ecec508ff339c88364e7c8eede0adf21
base_tree: 588705f86700a95e4a2326db607b8b80befc3284
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T20:09:30Z
plan0_scope: []
builder_returned: 2026-11-22T20:12:46Z
pilot_for: 2026-11-22T20:12:46Z
reviewed_tip: f7c304da0a356707245debeecf6a9ecf3dc1ae73
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/tests/test_guard.py
accepted_at: 1795378381.8
lane_stop: merged 2026-11-22T20:18:04Z
review_tree: 1a93bd215ca8
plan_verify: [python3 -m pytest plugin/tests/test_guard.py -q, python3 -m pytest plugin/tests/test_guard_option_inventory.py -q, python3 -m pytest plugin/tests/test_recover.py -q]
---
# Trunk red: test_guard.KnownVars: sampo recover --release/--why (T-5903) are options the guard does not read
## Raw request
> Trunk red: test_guard.KnownVars: sampo recover --release/--why (T-5903) are options the guard does not read
## Interpretation
Seen 2026-11-22 on foreman/build: python3 plugin/tests/run.py test_guard -k KnownVars fails, unguarded: sampo recover --release (both spellings) and --why. c5f551df8 (T-5903) added them to cli.py without a guard reader and test rows, so every gate run on trunk carries this red. Reading 1 (chosen): add the guard reader for both options (their values are text, never a command) with KnownVars rows, as for the other recover options.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_guard KnownVars passes with rows for recover --release and --why in both spellings — verify with `python3 plugin/tests/run.py test_guard -k KnownVars`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red first (red on trunk now); add the reader beside the other recover options; rerun test_guard whole
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 6.3s (1 jobs, 16 at a time; slowest: KnownVars 5s; cpu 5.4 s) / OK [ran] [tree 6f1663964a52] [world c30dcdb9a4] (2026-11-22T20:11:38Z)
- `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 11.3s (1 jobs, 16 at a time; slowest: KnownVars 5s; cpu 9.8 s) / OK (start tree + this task's tests) [ran] [tree 6f1663964a52] [world c30dcdb9a4] (2026-11-22T20:12:00Z)
- `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 8.1s (1 jobs, 16 at a time; slowest: KnownVars 6s; cpu 5.7 s) / OK [ran] [tree 6f1663964a52] [world c30dcdb9a4] (2026-11-22T20:12:00Z)
- (audit self) `read cli.py:10476-10478 (recover --release takes a lane ID, --why free text for the ledger) and the 4-line diff` → clean: both values are recorded, never run, so an exempt row with its reason is right; test_guard 759 tests green [tree 6f1663964a52] (2026-11-22T20:12:59Z)
- (audit adversary) `checked the exempt rows cannot hide a command-taking option: they name only recover --release and recover --why` → held: the scan still fails closed for any other unguarded option [tree 6f1663964a52] (2026-11-22T20:13:00Z)
- (audit self) `read the 4-line exempt-table diff in plugin/tests/test_guard.py; cli.py:11452-11454 defines --release ID (a lane id) and --why TEXT (ledger text), both recorded never run; test_guard KnownVars rerun on the current tree: 24 tests OK` → pass: the two rows are right, and the scan still fails closed for any other unguarded command option [tree 1a93bd215ca8] (2026-11-29T02:37:09Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 8.2s (1 jobs, 14 at a time; slowest: KnownVars 6s; cpu 5.9 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:39:45Z)
- `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 16.4s (1 jobs, 14 at a time; slowest: KnownVars 6s; cpu 10.6 s) / OK (start tree + this task's tests) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:40:21Z)
- `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 8.2s (1 jobs, 14 at a time; slowest: KnownVars 6s; cpu 5.9 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:40:21Z)
- (audit self) `read the merged diff f8b4259d7c vs 3addd9fe: test_guard.py 315-331 adds two _CMD_EXEMPT rows for recover --release (a lane ID) and recover --why (text); cli.py 12089-12091 defines --release ID and --why TEXT` → clean: both values are recorded, never run; the test still walks every command option and fails closed for any other one; the exempt rows carry their reasons [tree 65396b14bba0] (2026-12-01T07:40:22Z)
- (audit adversary) `checked the exempt rows cannot hide a command-taking option: recover.py 916-932 reads --release as a lane ID for release(p, tid) and stores --why as text in a loss_released ledger line (500 chars), with no subprocess or shell on either value` → held: the two keys exempt only these two options, and the scan still checks every other unguarded option [tree 65396b14bba0] (2026-12-01T07:40:23Z)
## Log
- 2026-11-22T20:09:09Z created
- 2026-11-22T20:09:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5969.builder.md
- 2026-11-22T20:09:30Z focused
- 2026-11-22T20:09:30Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T20:12:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T20:18:04Z merged worktree-agent-a79d5b777f71654e5 in merge train
- 2026-11-29T00:16:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a79d5b777f71654e5
- 2026-11-29T02:33:45Z lesson: a new CLI option whose help says 'commands' trips the guard parser scan; add its _CMD_EXEMPT row or a reader in the same commit
- 2026-11-29T02:33:45Z scope: the edit is the test_guard.py exempt table only, the one file the fix needs (T-5969's own lane)
- 2026-11-29T10:49:48Z planning pass: scope plugin/lib/sampo/recover.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: Trunk's test_guard KnownVars is green again: sampo recover --release and --why sit in the command-option scan's exempt table, since their values are a lane id and ledger text that are never run (T-5969).
TITLE: test_guard: exempt sampo recover --release/--why, text values never run (T-5969)
LESSON: A new CLI option whose help says 'commands' trips the guard's parser scan: add its _CMD_EXEMPT row (or a reader) in the same commit.
NUMBERS: none: a test-table fix
DOCS: none: test table only
WHY-NOT-CAUGHT: T-5903's lane did not run test_guard KnownVars; the scan caught it only at the gate.
LENSES: cost: two dict rows, no runtime path x 1 x ~100 agents = none; error: the scan still fails closed for any other unguarded option; races: none; test: test_guard.KnownVars.test_every_sampo_option_that_takes_a_command_is_refused_or_exempt, red on trunk; input: none, the values are never run.
## Regression test
none: test-table-only fix. The red was trunk's test_guard KnownVars before merge f8b4259d7c (the step log: red on trunk); the test named test_every_sampo_option_that_takes_a_command_is_refused_or_exempt is the regression test. The start tree with the task's tests is green (prove, 2026-12-01) because the four new rows are the fix itself
