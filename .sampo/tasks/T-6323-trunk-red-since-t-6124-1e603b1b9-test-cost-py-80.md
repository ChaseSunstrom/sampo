---
id: T-6323
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T08:33:36Z
updated: 2026-11-25T09:04:34Z
asked: derived
builder_model: haiku
base: ecd01c9b696de3c56478d808cf5a39f88338c303
base_tree: 1d1ed85f75842d4d9f4e5dc0fe60a3479ed9de78
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T08:34:06Z
plan0_scope: []
builder_returned: 2026-11-25T08:38:37Z
pilot_for: 2026-11-25T08:38:37Z
review_tree: 3e7c8912c6db
pilot_tip: a85bc6353380556c3f7d11aaa7fae8e17bfd675b
pilot_code: 968bd57a8ef9
pilot_ok: [adversary:a85bc6353380556c3f7d11aaa7fae8e17bfd675b]
pilot_outcome: changes
pilot_done_for: 2026-11-25T08:38:37Z
pilot_done_tip: a85bc6353380556c3f7d11aaa7fae8e17bfd675b
reviewed_tip: a85bc6353380556c3f7d11aaa7fae8e17bfd675b
ptier: trivial
ptier_why: tests only
accepted_tip: a85bc6353380556c3f7d11aaa7fae8e17bfd675b
accepted_at: 1795596066.1
lane_stop: merged 2026-11-25T08:44:01Z
verified: strong
---
# Trunk red since T-6124 (1e603b1b9): test_cost.py:807 class ByEffort(PerLane) inherits and reruns every PerLane test, which SuiteHygiene refuses (test_inherited_test_methods_run_only_where_the_docstring_says_reruns). Give ByEffort the shared setUp/helpers through a base with no tests (or a mixin), so PerLane's tests run once
## Raw request
> Trunk red since T-6124 (1e603b1b9): test_cost.py:807 class ByEffort(PerLane) inherits and reruns every PerLane test, which SuiteHygiene refuses (test_inherited_test_methods_run_only_where_the_docstring_says_reruns). Give ByEffort the shared setUp/helpers through a base with no tests (or a mixin), so PerLane's tests run once
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] SuiteHygiene is green — verify with `python3 plugin/tests/run.py test_suite_hygiene`
- [x] ByEffort runs only its own tests — verify with `python3 plugin/tests/run.py test_cost -k ByEffort`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: SuiteHygiene fails on trunk naming test_cost.py ByEffort(PerLane)
2. [x] move PerLane's setUp and helpers into a test-free base both classes extend; ByEffort's own tests unchanged
## Resume here
## Docs impact
none: test-only change, no user-facing behaviour.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k test_inherited_test_methods_run_only_where_the_docstring_says_reruns` → ✗ exit 1 · Ran 1 tests in 27.1s (1 jobs, 16 at a time; slowest: SuiteHygiene 8s; cpu 12.2 s; waited 6 s of 27 s wall for a slot (22%), 6 s summed over jobs) / FAILED (1 classes: test_suite_hygiene.SuiteHygiene) [ran] [tree 3c69d291e2fb] [world c30dcdb9a4] (2026-11-25T08:34:45Z)
- (step 2) `python3 plugin/tests/run.py test_suite_hygiene test_cost -k ByEffort` → ✗ exit 1 · run.py: no test matches test_suite_hygiene with -k ByEffort [ran] [tree 646ae0bceda6] [world c30dcdb9a4] (2026-11-25T08:35:14Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 2 tests in 3.8s (1 jobs, 16 at a time; slowest: ByEffort 0s; cpu 1.6 s) / OK [ran] [tree 646ae0bceda6] [world c30dcdb9a4] (2026-11-25T08:35:22Z)
- (step 2) `python3 plugin/tests/run.py test_suite_hygiene` → ✗ exit 1 · Ran 12 tests in 45.7s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 12s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s, DeadFunctions 8s; cpu 54.6 s; waited 16 s of 46 s wall for a slot (35%), 38 s summed over jobs) / FAILED (1 classes: test_suite_hygiene.ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child) [ran] [tree 646ae0bceda6] [world c30dcdb9a4] (2026-11-25T08:36:10Z)
- (step 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 11 tests in 19.8s (11 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 9s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 6s, DeadFunctions 5s; cpu 33.3 s); 1 more green in the cache / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:37:18Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k test_the_claude_root_is_the_config_dir` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: FixInClaudeFolder 0s; cpu 1.0 s) / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:37:20Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene test_cost -k ByEffort` → ✗ exit 1 · run.py: no test matches test_suite_hygiene with -k ByEffort [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:37:27Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k PerLane` → exit 0 · Ran 17 tests in 2.4s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 2.1 s) / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:37:30Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k VsNative` → exit 0 · Ran 11 tests in 1.2s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 1.1 s) / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:37:32Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 92 tests in 22.8s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 4s, DocsImpactResolve 3s; cpu 33.7 s); 55 more green in the cache / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:38:00Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:38:03Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 15.1s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 12 more green in the cache / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:39:05Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: ByEffort 0s; cpu 1.3 s) / OK [ran] [tree 3e7c8912c6db] [world c30dcdb9a4] (2026-11-25T08:39:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3e7c8912c6db] (2026-11-25T08:39:17Z)
- (audit intent) `read the 4 tripwire flags behind the intent verdict against the corrected criteria (AC1 test_suite_hygiene, AC2 test_cost -k ByEffort, both with OK evidence in the lane)` → flags 1-2 were about my original combined AC command, since split and both green; flag 3: test_lanepilot_fix.py ConfigDir is the second trunk-red class test_suite_hygiene names, so in scope; flag 4: CHANGELOG claims only the two named classes green, acceptable [tree 3e7c8912c6db] (2026-11-25T08:41:02Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 38.8s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 16s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 10s, DeadFunctions 9s; cpu 55.9 s; waited 5 s of 39 s wall for a slot (14%), 19 s summed over jobs; left free slots to others: fair share 3 s of 39 s wall) / OK [ran] [tree 003977236c78] [world c30dcdb9a4] (2026-11-25T09:04:00Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: ByEffort 1s; cpu 1.4 s) / OK [ran] [tree 003977236c78] [world c30dcdb9a4] (2026-11-25T09:04:00Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k test_inherited_test_methods_run_only_where_the_docstring_says_reruns` → exit 0 · Ran 1 tests in 12.0s (1 jobs, 16 at a time; slowest: SuiteHygiene 9s; cpu 9.1 s) / OK [ran] [tree 003977236c78] [world c30dcdb9a4] (2026-11-25T09:04:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a85bc6353)` → as recorded before the merge, after lane tip a85bc6353 [tree 003977236c78] (2026-11-25T09:04:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a85bc6353)` → as recorded before the merge, after lane tip a85bc6353 [tree 003977236c78] (2026-11-25T09:04:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a85bc6353)` → as recorded before the merge, after lane tip a85bc6353 [tree 003977236c78] (2026-11-25T09:04:00Z)
## Log
- 2026-11-25T08:33:36Z created
- 2026-11-25T08:33:41Z set priority=urgent
- 2026-11-25T08:33:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6323.builder.md
- 2026-11-25T08:34:06Z focused
- 2026-11-25T08:34:06Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T08:38:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T08:38:47Z criterion 1 verify: `python3 plugin/tests/run.py test_suite_hygiene test_cost -k ByEffort` → `python3 plugin/tests/run.py test_suite_hygiene`
- 2026-11-25T08:38:47Z criterion 1 text: SuiteHygiene is green and ByEffort runs only its own tests → SuiteHygiene is green
- 2026-11-25T08:44:01Z merged worktree-agent-ad913687df7dfca06 in merge train
- 2026-11-25T09:04:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T09:04:19Z done
- 2026-11-25T09:04:19Z land: close commit pending
- 2026-11-25T09:04:32Z committed c6ddefa16 (1 file)
- 2026-11-25T09:04:34Z land: close committed
- 2026-11-25T09:04:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad913687df7dfca06
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6231 [FIX M, active, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- T-3815 [PERFORMANCE M, done, 3 steps] PERFORMANCE: 238 test runs come from test classes that inherit another class's test_… — lesson: A test class that inherits another …
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The cost tests' ByEffort class no longer reruns PerLane's tests, so the suite hygiene check is green on trunk again (T-6323).
TITLE: Trunk red: ByEffort reruns PerLane's tests; shared fixtures move to a test-free base (T-6323)
LESSON: A test class that extends another test class inherits its test methods; share fixtures through a base with no tests.
NUMBERS: none: a test-only red-to-green fix, no runtime metric measured.
DOCS: none: test-only change, no user-facing behaviour.
LENSES: cost: test-only change, no runtime cost; error: test-only, and safe_config_dir skipTest fails closed when no safe root; races: none, no late captures; test: test_suite_hygiene's test_inherited_test_methods_run_only_where_the_docstring_says_reruns fails without the change (red at step 1); input: none, no untrusted text or paths.
## Measurements
none: a test-only red-to-green fix, no runtime metric measured.
## Lessons
- A test class that extends another test class inherits its test methods; share fixtures through a base with no tests.
## Plan gaps
- failed first: step 1 red: SuiteHygiene fails on trunk naming test_cost.py ByEffort(PerLane)
- failed first: step 2 move PerLane's setUp and helpers into a test-free base both classes extend; ByEffort's own tests un…
## Files touched
- plugin/tests/test_cost.py
- plugin/tests/test_lanepilot_fix.py
