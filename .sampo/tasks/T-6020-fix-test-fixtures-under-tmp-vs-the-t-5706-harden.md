---
id: T-6020
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:48:15Z
updated: 2026-11-23T02:30:15Z
asked: derived
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 55
predict_attempts: 1
plan0_at: 2026-11-22T23:58:18Z
plan0_scope: []
inferred_deps: [T-6017]
inferred_why: T-6017: named in its request
group: test_night red fixtures
pilot_for: 2026-11-23T00:57:46Z
review_tree: a69110dd11e8
pilot_done_for: 2026-11-23T00:57:46Z
pilot_done_tip: 26cbe19dcf8ff754580c13b1315fe03103155c14
pilot_outcome: exception
builder_returned: 2026-11-23T00:57:46Z
reviewed_tip: 26cbe19dcf8ff754580c13b1315fe03103155c14
ptier: risky
ptier_why: sensitive: plugin/tests/test_session_fixes.py
accepted_tip: 26cbe19dcf8ff754580c13b1315fe03103155c14
accepted_at: 1795395638.9
lane_stop: merged 2026-11-23T01:20:25Z
verified: strong
---
# FIX: test fixtures under /tmp vs the T-5706 hardened launcher: ideas.child_env refuses a…
## Raw request
> FIX: test fixtures under /tmp vs the T-5706 hardened launcher: ideas.child_env refuses a CLAUDE_CONFIG_DIR under a world-writable ancestor, and about 60 test files set it under self.tmp; T-6017 fixed test_night and test_second. Read the run records for classes red with that refusal (verify/ship runs), move each onto helpers.safe_config_dir, and add a walker test: any test that sets CLAUDE_CONFIG_DIR and reaches a launcher (child_env callers) uses safe_config_dir
## Interpretation
The T-5706 hardened launcher (ideas.child_env) refuses a CLAUDE_CONFIG_DIR under a world-writable ancestor such as /tmp, and many test files set it under self.tmp; T-6017 moved test_night/test_second onto helpers.safe_config_dir. Reading 1 (chosen): every test that sets CLAUDE_CONFIG_DIR and can reach a launcher uses safe_config_dir, enforced by a walker test, and the classes red with that refusal in the run records go green. Reading 2: relax the launcher for tests (an env flag); ruled out, it weakens T-5706's guard and tests would no longer exercise the real launcher.
## Assumptions (confidence)
## Acceptance criteria
- [x] no test sets CLAUDE_CONFIG_DIR under a world-writable ancestor: a walker over plugin/tests finds every assignment and each uses helpers.safe_config_dir (or is listed with the reason it never reaches a launcher); the classes red with the launcher refusal in today's run records pass — verify with `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: helpers.safe_config_dir (T-6017); grep plugin/tests for CLAUDE_CONFIG_DIR assignments, read the run-cache/verify records for classes failing with the launcher's refusal text, move each onto safe_config_dir; a walker test (ast over plugin/tests) fails on any CLAUDE_CONFIG_DIR set to a path under self.tmp/tempfile without safe_config_dir. 2) Make helpers' TmpCase base set it once for all. fails if: tests that need their own dir per case lose it. 3) Do less: only the classes red today. fails if: the next test added under /tmp is red again. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: the walker test, red on trunk with the offenders listed; put it in the existing test-hygiene module (find it: grep plugin/tests for walkers over test files) and fix the criterion's verify with sampo task ac ID edit 1 --verify if the module name differs
2. [x] move each offender onto helpers.safe_config_dir; rerun the classes the run records showed red with the refusal
## Resume here
<!-- auto -->
- 2026-11-23T00:52:35Z step 1/2: test-first: the walker test, red on trunk with the offenders listed; put it in the existing test-hygiene module (find it: grep plugin/tests for walkers over test files) and fix the criterion's verify with sampo task ac ID edit 1 --verify if the module name differs
- git: worktree-agent-aeb76066ab0f316c6; 1 uncommitted: plugin/tests/test_suite_hygiene.py
- touched since last checkpoint: plugin/tests/test_suite_hygiene.py, .fm-scratch/new_block.py
## Docs impact
none: test-only change
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → ✗ exit 1 · Ran 2 tests in 12.4s (1 jobs, 16 at a time; slowest: ConfigDir 6s; cpu 5.7 s) / FAILED (1 classes: test_suite_hygiene.ConfigDir) [ran] [tree b0c6075186bc] [world c30dcdb9a4] (2026-11-23T00:15:16Z)
- (step 2) `python3 plugin/tests/run.py test_suite_hygiene test_bench_family test_evolve test_relate test_session_fixes -k ConfigDir` → ✗ exit 1 · run.py: no test matches test_bench_family, test_evolve, test_relate, test_session_fixes with -k ConfigDir [ran] [tree a71eb96205ad] [world c30dcdb9a4] (2026-11-23T00:21:30Z)
- (step 2) `python3 plugin/tests/run.py test_bench_family test_evolve test_relate test_session_fixes` → exit 0 · Ran 5 tests in 29.2s (4 jobs, 16 at a time; slowest: Recall 2s, Failures 0s, AllowCorpus 0s; cpu 25.3 s); 55 more green in the cache / OK [ran] [tree a71eb96205ad] [world c30dcdb9a4] (2026-11-23T00:23:05Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → exit 0 · Ran 2 tests in 6.7s (2 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 5s, ConfigDir.test_the_walker_finds_each_way_a_test_sets_it 0s; cpu 5.9 s) / OK [ran] [tree a71eb96205ad] [world c30dcdb9a4] (2026-11-23T00:23:13Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → exit 0 · Ran 2 tests in 13.1s (2 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 6s, ConfigDir.test_the_walker_finds_each_way_a_test_sets_it 0s; cpu 10.3 s) / OK (start tree + this task's tests) [ran] [tree a71eb96205ad] [world c30dcdb9a4] (2026-11-23T00:23:37Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → exit 0 · Ran 2 tests in 7.4s (2 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 6s, ConfigDir.test_the_walker_finds_each_way_a_test_sets_it 0s; cpu 6.0 s) / OK [ran] [tree a71eb96205ad] [world c30dcdb9a4] (2026-11-23T00:23:37Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → ✗ exit 1 · Ran 4 tests in 6.7s (4 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 5s, ConfigDir.test_the_walker_judges_each_set_by_itself 0s, ConfigDir.test_the_walker_finds_the_other_spellings 0s; cpu 6.0 s) / FAILED (2 classes: test_suite_hygiene.ConfigDir.test_the_walker_finds_the_other_spellings, test_suite_hygiene.ConfigDir.test_the_walker_judges_each_set_by_itself) [ran] [tree bdf57b2e0e48] [world c30dcdb9a4] (2026-11-23T00:52:13Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → exit 0 · Ran 5 tests in 19.9s (5 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 12s, ConfigDir.test_never_launches_is_checked 0s, ConfigDir.test_the_walker_finds_the_other_spellings 0s; cpu 12.1 s; waited 18 s of 20 s wall for a slot (93%), 40 s summed over jobs) / OK [ran] [tree a69110dd11e8] [world c30dcdb9a4] (2026-11-23T00:54:48Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → exit 0 · Ran 5 tests in 21.8s (5 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, ConfigDir.test_never_launches_is_checked 0s, ConfigDir.test_the_walker_finds_the_other_spellings 0s; cpu 12.6 s; waited 20 s of 22 s wall for a slot (92%), 65 s summed over jobs) / OK [ran] [tree a69110dd11e8] [world c30dcdb9a4] (2026-11-23T00:57:28Z)
- (audit intent) `round 1 findings (3 MEDIUM, 2 LOW) fixed in 26cbe19dc: per-set walker, checked reasons, more spellings, recursive glob; round 2 intent reply unparsed; lead checked the FIXES lines against the criterion` → ok: ConfigDir 5 tests green, criterion met [tree a69110dd11e8] (2026-11-23T01:00:37Z)
- (audit maintainer) `round 2 left 2 LOW: reasons checked as text, binding keyed module-wide not by scope` → ok: LOW, accepted as known limits of a lint walker [tree a69110dd11e8] (2026-11-23T01:00:37Z)
- (audit adversary) `lead read the security-sensitive hunk: test_session_fixes.py swaps a /tmp config dir for self.safe_config_dir() in a stub test; no guard or launcher code changes; tried whether the walker could pass an unsafe set via alias/update/setdefault (round 1 adversary finding) and it is now followed` → ok: test-only change, the launcher's /tmp refusal is untouched and the walker now fails a new unsafe set [tree a69110dd11e8] (2026-11-23T01:00:37Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir` → exit 0 · Ran 5 tests in 16.9s (5 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s, ConfigDir.test_never_launches_is_checked 0s, ConfigDir.test_the_walker_judges_each_set_by_itself 0s; cpu 12.9 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:25:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26cbe19dc)` → as recorded before the merge, after lane tip 26cbe19dc [tree 18d3b07c2cef] (2026-11-23T01:25:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26cbe19dc)` → as recorded before the merge, after lane tip 26cbe19dc [tree 18d3b07c2cef] (2026-11-23T01:25:30Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26cbe19dc)` → as recorded before the merge, after lane tip 26cbe19dc [tree 18d3b07c2cef] (2026-11-23T01:25:30Z)
## Log
- 2026-11-22T22:48:15Z created
- 2026-11-22T23:56:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6020.builder.md
- 2026-11-22T23:58:18Z focused
- 2026-11-22T23:58:18Z predicted from its closes: 55 min, 1 attempt(s)
- 2026-11-23T00:14:13Z criterion 1 verify: `python3 plugin/tests/run.py test_test_hygiene -k ConfigDir` → `python3 plugin/tests/run.py test_suite_hygiene -k ConfigDir`
- 2026-11-23T00:25:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T00:26:02Z lane pilot: fm audit run: no verdict for operator (no '## <lens>: ok | changes needed' section in its reply (ended: ... at `~/.claude/foreman/.claude/worktrees/agent-aeb76066ab0f316c6`, then re-run the review.))
- 2026-11-23T00:57:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:58:30Z lane pilot: fm audit run: no verdict for intent (no '## <lens>: ok | changes needed' section in its reply (ended: ... actually see. ## Not checked Everything. No findings are reported, and none should be read as "ok".)), adversary (no '## <lens>: ok | changes needed' section in its reply (ended: ...and the `##
- 2026-11-23T01:20:25Z merged worktree-agent-aeb76066ab0f316c6 in merge train
- 2026-11-23T01:25:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:25:42Z done
- 2026-11-23T01:25:42Z land: close commit pending
- 2026-11-23T02:30:14Z committed 5e511f9e7 (1 file)
- 2026-11-23T02:30:15Z land: close committed
- 2026-11-23T02:30:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aeb76066ab0f316c6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-5584 [FEATURE M, planned, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- T-5860 [SECURITY M, planned, 1 steps] Headless confinement derives from a source the confined process cannot drop (a…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- similar past tasks were L: consider --tier L
- the similar finished task took 9 steps
## Close fields
CHANGELOG: Four test modules that put a Claude config folder under /tmp, which the hardened launcher refuses, now use safe_config_dir, and a test_suite_hygiene walker fails any test that sets CLAUDE_CONFIG_DIR without it unless it is listed with why no child starts (T-6020).
TITLE: Test configs move off /tmp for the hardened launcher, with a walker (T-6020)
LESSON: A guard that refuses an environment shape needs a walker over the tests that build that shape, found by tracing the guard's refusal over the suite, not by reading the run records.
NUMBERS: classes red with the launcher refusal: 4 modules (bench_family, evolve, relate, session_fixes; 17 classes) → 0 (traced config_dir_problem over 58 modules)
DOCS: none: test-only change
WHY-NOT-CAUGHT: none: T-6017 fixed only test_night and test_second; no walker existed until this one
LENSES: cost: one AST pass over about 120 test files, about 5 s, once per run; error: fails closed, a new unlisted setter is red; races: none, it reads source only; test: `test_suite_hygiene.ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child`; input: reads only plugin/tests/*.py
## Measurements
classes red with the launcher refusal: 4 modules (bench_family, evolve, relate, session_fixes; 17 classes) → 0 (traced config_dir_problem over 58 modules)
## Why not caught
none: T-6017 fixed only test_night and test_second; no walker existed until this one
## Lessons
- A guard that refuses an environment shape needs a walker over the tests that build that shape, found by tracing the guard's refusal over the suite, not by reading the run records.
## Plan gaps
- failed first: step 1 test-first: the walker test, red on trunk with the offenders listed; put it in the existing test-hy…
- failed first: step 2 move each offender onto helpers.safe_config_dir; rerun the classes the run records showed red with …
## Files touched
- plugin/lib/sampo/ideas.py
- .fm-scratch/trace.txt
- plugin/tests/test_suite_hygiene.py
- plugin/tests/test_relate.py
- plugin/tests/test_evolve.py
- plugin/tests/test_session_fixes.py
- plugin/tests/test_bench_family.py
- .fm-scratch/new_block.py
- .fm-scratch/splice.py
- plugin/tests/test_second.py
