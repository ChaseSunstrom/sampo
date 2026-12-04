---
id: T-4811
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-16T15:54:29Z
updated: 2026-11-18T08:39:23Z
group: guard reads and parsing
rival_at: 2026-11-17T11:34:41Z
rival_split: true
builder_model: haiku
base: 44179463feffa4f0e299b65d68cc97f8161e21ff
base_tree: dba2ab59f9251375767f1e4629d25e0536acae99
predict_minutes: 60
predict_attempts: 1
plan0_at: 2026-11-17T11:36:00Z
plan0_scope: []
builder_returned: 2026-11-17T12:07:50Z
lane_stop: merged 2026-11-17T16:06:07Z
lane_verified: 918e76eedc1dd0a9d093241a2a0b43d62f468ea0
verified: strong
unproven: [docs, meaning]
---
# Ward's script read is superlinear in a long shell script's prefix, and misreads a trap's…
## Raw request
> FIX: Ward's script read is superlinear in a long shell script's prefix, and misreads a trap's rm -rf of a mktemp dir. Measured with sampo guard try on kith's ci/vm.sh (259 KB, 3566 lines): its first 300 lines read in 170 ms, 410 in 578 ms, 450 in 1395 ms, 600 past the 2 s hard budget, so every VM test is refused as 'too long to read in time'. Each 50-line slice alone reads in about 100 ms, and lines 1-300 plus 401-450 together in 177 ms: the cost comes from lines 1-283 (argument parsing in a while/case, many assignments) combined with 301-450, which suggests variable state forking per branch. Repeated constructs (40-320 copies of pipes, substitutions, functions, nested ifs, nested function calls) all read in under 200 ms. Separately, the prefix to line 410 is denied 'rm-outside: recursive delete of ~/==' for a trap of rm -rf "$work" where work=$(mktemp -d), a misread value. kith task T-0640 waits on this; the kith session did not edit the guard.
## Interpretation
Reading 1: Ward's shell-script read (fmguard _check_script and its variable tracking) keeps one variable state per branch path, so a long argument-parsing while/case plus later if/case arms multiply the states (lines 1-283 with 301-450 of a 3566-line CI script: 170 ms at 300 lines, 1.4 s at 450, past the 2 s budget at 600), and every run of that script is refused as too long to read. Separately a trap's rm -rf "$work" with work=$(mktemp -d) is misread as a recursive delete of a home path. Chosen.
Reading 2: the budget is simply too small for big scripts. Ruled out: the cost is superlinear in the prefix (each 50-line slice alone reads in ~100 ms), so any budget is passed a few hundred lines later.
## Assumptions (confidence)
## Acceptance criteria
- A synthetic script of the same shapes (a while/case argument parser of ~280 lines with many assignments, then 3000+ lines of if/case/functions; no copy of another project's file) is read inside the 2 s budget, and its read time grows about linearly: 2x the lines costs at most ~3x the time :: python3 plugin/tests/run.py test_guard_script_scale
- trap 'rm -rf "$work"' EXIT after work=$(mktemp -d) is allowed (a fresh temp dir), while rm -rf "$HOME/x" in the same shape is still denied :: python3 plugin/tests/run.py test_guard_script_scale
- every existing guard test stays green :: python3 plugin/tests/run.py test_guard test_guard_diff
- [x] sampo guard try on a synthetic 3566-line, ~259 KB script of the measured shapes answers inside the 2 s budget, not 'too long to read in time' — verify with `python3 plugin/tests/run.py test_guard_script_scale`
- [x] the read of a prefix costs about the sum of its parts: lines 1-300 with 301-450 read in under 2x the time of the two slices alone (no state multiplication across the argument parser's branches) — verify with `python3 plugin/tests/run.py test_guard_script_scale`
## Non-goals
No copy of the other project's script into this repo or its tests (the fixture is synthetic, same shapes); no change to which commands are dangerous; no edit of the other project's script to dodge the read (the kith session did not edit the guard, and this fix must not need it to); repeated constructs that already read fast (pipes, substitutions, functions, nested ifs and calls) only need to stay fast. kith task T-0640 waits on this; unblocking it is that session's step once this ships (no criterion here can run its tests).
## Approach (options → choice → why)
1. Use what exists: join the variable states at each branch end (if/elif/else, case arms, loop exits) into one state whose values are the union of the arms' values (capped; past the cap a variable is unknown, which reads as the guard already reads unknown values), so states never multiply; give $(mktemp …) a value the reader knows as a fresh temp path. Likely outcome: linear reads, same verdicts. Failure mode: a join that loses a dangerous value lets a delete through (tests pin the denials).
2. Do less: cap the number of forked states (past N, variables become unknown). Likely outcome: bounded time. Failure mode: more unknowns, more false denials on big scripts.
3. Raise the 2 s budget. Likely outcome: vm.sh passes today. Failure mode: superlinear growth passes any budget soon after, and the hook gets slow.
Choice 1 (75%): it removes the multiplication rather than hiding it; option 2's cap stays as the backstop inside the join.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: scale and mktemp-trap (test_guard_script_scale.py)
2. [x] join branch states in the script reader; mktemp value
3. [x] close: guard tests, replay, docs
## Resume here
<!-- auto -->
- 2026-11-17T12:16:00Z steps 3/3 done
- git: worktree-agent-a87750980d8d3acc1; 0 uncommitted
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_zz_probe.py, plugin/tests/test_guard_script_scale.py, docs/map/files-lib-5.md
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 6 tests in 9.1s (1 jobs, 8 at a time; slowest: ScriptScale 5s; cpu 7.6 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree a022cdb6ade2] [world c30dcdb9a4] (2026-11-17T11:36:45Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 6 tests in 9.1s (1 jobs, 8 at a time; slowest: ScriptScale 5s; cpu 7.6 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree a022cdb6ade2] [world c30dcdb9a4] (2026-11-17T11:36:45Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 8 tests in 18.1s (1 jobs, 8 at a time; slowest: ScriptScale 16s; cpu 17.5 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree b873d7fa2beb] [world c30dcdb9a4] (2026-11-17T11:47:09Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 8 tests in 18.1s (1 jobs, 8 at a time; slowest: ScriptScale 16s; cpu 17.5 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree b873d7fa2beb] [world c30dcdb9a4] (2026-11-17T11:47:09Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 14.5s (1 jobs, 8 at a time; slowest: ScriptScale 13s; cpu 14.0 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree 8c9691618087] [world c30dcdb9a4] (2026-11-17T11:49:44Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 14.5s (1 jobs, 8 at a time; slowest: ScriptScale 13s; cpu 14.0 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree 8c9691618087] [world c30dcdb9a4] (2026-11-17T11:49:44Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 15.7s (1 jobs, 8 at a time; slowest: ScriptScale 14s; cpu 14.4 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree 52d609934b5c] [world c30dcdb9a4] (2026-11-17T11:52:43Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 15.7s (1 jobs, 8 at a time; slowest: ScriptScale 14s; cpu 14.4 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree 52d609934b5c] [world c30dcdb9a4] (2026-11-17T11:52:43Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 8.1s (1 jobs, 8 at a time; slowest: ScriptScale 7s; cpu 7.6 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree cbbcc033ddaf] [world c30dcdb9a4] (2026-11-17T11:59:16Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 8.1s (1 jobs, 8 at a time; slowest: ScriptScale 7s; cpu 7.6 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree cbbcc033ddaf] [world c30dcdb9a4] (2026-11-17T11:59:16Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 9.1s (1 jobs, 8 at a time; slowest: ScriptScale 7s; cpu 8.3 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree 3fd7c22f6049] [world c30dcdb9a4] (2026-11-17T12:00:35Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → ✗ exit 1 · Ran 9 tests in 9.1s (1 jobs, 8 at a time; slowest: ScriptScale 7s; cpu 8.3 s) / FAILED (1 classes: test_guard_script_scale.ScriptScale) [ran] [tree 3fd7c22f6049] [world c30dcdb9a4] (2026-11-17T12:00:35Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · Ran 9 tests in 10.3s (1 jobs, 8 at a time; slowest: ScriptScale 6s; cpu 9.7 s) / OK [ran] [tree 789b6130dc91] [world c30dcdb9a4] (2026-11-17T12:01:14Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · Ran 9 tests in 10.3s (1 jobs, 8 at a time; slowest: ScriptScale 6s; cpu 9.7 s) / OK [ran] [tree 789b6130dc91] [world c30dcdb9a4] (2026-11-17T12:01:14Z)
- (step 2) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 9 more green in the cache / OK [ran] [tree 58aca42044f1] [world c30dcdb9a4] (2026-11-17T12:02:57Z)
- (step 1) `python3 plugin/tests/run.py test_guard_script_scale -k shapes` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: ScriptScale 0s; cpu 0.7 s) / OK [ran] [tree 58aca42044f1] [world c30dcdb9a4] (2026-11-17T12:06:04Z)
- (step 3) `python3 plugin/tests/run.py test_guard_script_scale test_guard test_guard_diff` → exit 0 · Ran 67 tests in 32.3s (17 jobs, 8 at a time; slowest: Mutation 9s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 6s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 3s; cpu 30.5 s; waited 21 s of 32 s wall for a slot (65%), 74 s summed over jobs; left free slots to others: a priority run 1 s of 32 s wall); 539 more green in the cache / OK [ran] [tree 4160639253f4] [world c30dcdb9a4] (2026-11-17T12:07:33Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 11 more green in the cache / OK [ran] [tree 8ab989864eac] [world c30dcdb9a4] (2026-11-17T18:18:08Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 11 more green in the cache / OK [ran] [tree 8ab989864eac] [world c30dcdb9a4] (2026-11-17T18:18:08Z)
- (audit intent) `read the merged diff (fc21958fc, cbe99cfb4) and its independent review (1 MEDIUM, 2 LOW), each fixed with a test in cbe99cfb4` → Ward reads a long shell script in linear time (3566-line synthetic 4.1 s -> 1.4 s CPU) and keeps a mktemp -d folder known across trap 'rm -rf "$work"' EXIT [tree 8ab989864eac] (2026-11-17T18:18:08Z)
- (audit adversary) `read the merged diff (fc21958fc, cbe99cfb4) and its independent review (1 MEDIUM, 2 LOW), each fixed with a test in cbe99cfb4` → the review's MEDIUM (a computed command in a brace group or case arm hiding a $(cd /; rm -rf tmp) tail) is pinned refused by test_guard_script_scale; names built by read, mapfile, readarray, getopts, let, declare or (( )) are carried as unknown, and GLOBIGNORE, SHELLOPTS, BASHOPTS, POSIXLY_CORRECT, GIT_DIR, GIT_WORK_TREE and GIT_INDEX_FILE are carried, so none turns a refused command into an allowed one; the mktemp folder is known only as a temp path, never as a protected one [tree 8ab989864eac] (2026-11-17T18:18:08Z)
- (audit maintainer) `read the merged diff (fc21958fc, cbe99cfb4) and its independent review (1 MEDIUM, 2 LOW), each fixed with a test in cbe99cfb4` → the carried-state change keeps one model (no per-piece _name_computed call, which cost 3 s); the timing test starts each read as a top-level read does [tree 8ab989864eac] (2026-11-17T18:18:08Z)
## Log
- 2026-11-16T15:54:29Z created
- 2026-11-17T11:06:07Z set priority=urgent
- 2026-11-17T11:06:07Z raised to urgent: kith T-0525, T-0556, T-0640 are blocked on it; 5 script-was-too-long blocks on kith ci/vm.sh in the last digest (self-improvement pass 2026-11-17)
- 2026-11-17T11:34:10Z set status=planned
- 2026-11-17T11:35:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4811.builder.md
- 2026-11-17T11:35:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4811.builder.md
- 2026-11-17T11:36:00Z focused
- 2026-11-17T11:36:00Z predicted from its closes: 60 min, 1 attempt(s)
- 2026-11-17T12:07:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-17T12:35:33Z hypothesis: the memo clear mid-read made the budget read slow after the new test; ruled out (half eviction kept 3.6 s); next: module lists left non-empty by a refused check
- 2026-11-17T16:06:07Z merged worktree-agent-a87750980d8d3acc1 in merge train
- 2026-11-17T17:30:43Z verified: the full suite is green on d5c2e077c, which contains 918e76eed
- 2026-11-17T18:21:01Z done
- 2026-11-17T18:21:05Z committed cadc2a740 (1 file)
- 2026-11-18T08:39:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a87750980d8d3acc1
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: fix the guard's shell-script reader (likely in `plugin/lib/fmguard.py`, the `sampo guard try` path) so cost is roughly linear in script length, and so `trap 'rm -rf "$work"' EXIT` with `work=$(mktemp -d)` is evaluated as an unknown/temp value rather than a literal path, ending the `rm-ou…
- Two independent bugs: (a) performance blowup from state forking, (b) command-substitution values being misresolved. They share a symbolic-variable-state model but could be fixed and shipped separately.
- Narrower: only raise or relax the 2 s read budget, or fall back to "allow with warning" for long scripts. This hides the superlinearity and leaves the misread alone.
- Out of scope: edit kith's `ci/vm.sh` to avoid the trigger. The request says the guard is at fault and the kith session didn't touch it.
Approaches:
- Fix the state model: find where the walker copies the variable environment on each `case` branch, `if` arm or loop body (deep copy of a dict per branch). Replace it with copy-on-write or a persistent/chained scope, or merge branch states at the join into a "possibly X or Y" set capped in size, so t…
- Bound the state explicitly: cap the number of tracked variables or alternative values per variable, and degrade overflow to "unknown". This is simpler and has a guaranteed bound, but loses precision and could turn deny/allow decisions in existing guard tests into unknown.
- Fix the `$(...)` misread separately: in the assignment evaluator, make `work=$(mktemp -d)` bind `work` to an opaque "tmp-unknown" value, not to the `$HOME/==`-looking string it currently produces. Then make the `rm-outside` rule treat an unresolved or tmp-derived target as non-literal. This must al…
- Cheapest stopgap: memoize or skip re-reading a function or branch body whose input state is unchanged. This might hide the symptom, but it won't fix the fork and the quadratic behaviour could return elsewhere.
Failure modes:
- Merging branch states loses precision in the unsafe direction: a variable that is a safe temp dir in one branch and `/` or `$HOME` in another gets treated as safe, so a real `rm -rf "$var"` stops being denied. The merge needs to keep the dangerous alternative visible, with tests for both.
- The `'rm-outside: ... ~/=='` value suggests that a quoting or expansion fallback (an empty or unset variable collapsing a path, or `==` leaking in from a parse of `$(`) is the real cause. Fixing only the `mktemp` special case would leave other `$(cmd)` assignments misread, so the root cau…
- The trap body runs at EXIT, after all assignments. If the reader evaluates it eagerly at definition time, or with the state from the final branch only, `$work` will resolve differently from what is intended. A fix that only works for a trap defined after `work=` would miss `ci/vm.sh`'s real orderin…
- Verifying only with the small repeated-construct tests, which all read under 200 ms, will pass without exercising the bug. The regression test needs a synthetic or trimmed `vm.sh`-shaped script (a large `while/case` argument parser followed by 150 or more lines of branching code), with a timing or …
## Dissent
- [x] rival reading: Likeliest: fix the guard's shell-script reader (likely in `plugin/lib/fmguard.py`, the `sampo guard try` path) so cost is roughly linear in script length, and so `trap 'rm -rf "$work"' EXIT` with `work=$(mktemp -d)` is evaluated as an unknown/temp value rather than a literal path, ending the `rm-ou… — answered: adopted: it is Reading 1
- [x] rival reading: Two independent bugs: (a) performance blowup from state forking, (b) command-substitution values being misresolved. They share a symbolic-variable-state model but could be fixed and shipped separately. — answered: adopted: two steps, one test file; the mktemp misread is its own criterion
- [x] rival reading: Narrower: only raise or relax the 2 s read budget, or fall back to "allow with warning" for long scripts. This hides the superlinearity and leaves the misread alone. — answered: rejected: Reading 2 ruled out; superlinear growth passes any budget
- [x] rival reading: Out of scope: edit kith's `ci/vm.sh` to avoid the trigger. The request says the guard is at fault and the kith session didn't touch it. — answered: adopted: a Non-goal (no edit of the other project's script)
- [x] rival approach: Fix the state model: find where the walker copies the variable environment on each `case` branch, `if` arm or loop body (deep copy of a dict per branch). Replace it with copy-on-write or a persistent/chained scope, or merge branch states at the join into a "possibly X or Y" set capped in size, so t… — answered: adopted: it is option 1 (join or copy-on-write at branch ends)
- [x] rival approach: Bound the state explicitly: cap the number of tracked variables or alternative values per variable, and degrade overflow to "unknown". This is simpler and has a guaranteed bound, but loses precision and could turn deny/allow decisions in existing guard tests into unknown. — answered: adopted as the backstop inside the join (option 1's cap), not alone
- [x] rival approach: Fix the `$(...)` misread separately: in the assignment evaluator, make `work=$(mktemp -d)` bind `work` to an opaque "tmp-unknown" value, not to the `$HOME/==`-looking string it currently produces. Then make the `rm-outside` rule treat an unresolved or tmp-derived target as non-literal. This must al… — answered: adopted: mktemp's value is a known fresh temp path, its own criterion
- [x] rival approach: Cheapest stopgap: memoize or skip re-reading a function or branch body whose input state is unchanged. This might hide the symptom, but it won't fix the fork and the quadratic behaviour could return elsewhere. — answered: rejected: hides the fork; the scale test would still fail past the memo
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4742 [FIX M, done, 1 steps] FIX!: a project the user set to full autonomy silently drops to standard every day:… — lesson: a forgiveness rule on a safety brake pairs t…
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: Ward reads a long shell script in linear time (a 3566-line script 4.1 s → 1.4 s) and keeps a `mktemp -d` folder known across `trap 'rm -rf "$work"' EXIT` (T-4811)
TITLE: Ward: long scripts read linearly, mktemp dir known across its trap (T-4811)
LESSON: Profile a "superlinear" report on a synthetic fixture before trusting the hypothesis; the cost was a high per-piece constant (re-read tails, doubled carried state), not state that grows.
NUMBERS: 3566-line synthetic read: 4.1 s → 1.4 s CPU (`test_guard_script_scale`, process_time)
DOCS: docs/map/files-lib-5.md
WHY-NOT-CAUGHT: none: no test fed Ward a multi-thousand-line script or a trap-removed mktemp dir; `test_guard_script_scale` now does both.
## Measurements
3566-line synthetic read: 4.1 s → 1.4 s CPU (`test_guard_script_scale`, process_time)
## Why not caught
none: no test fed Ward a multi-thousand-line script or a trap-removed mktemp dir; `test_guard_script_scale` now does both.
## Lessons
- Profile a "superlinear" report on a synthetic fixture before trusting the hypothesis; the cost was a high per-piece constant (re-read tails, doubled carried state), not state that grows.
## Files touched
- plugin/tests/test_guard_script_scale.py
- plugin/tests/test_zz_probe.py
- plugin/lib/fmguard.py
- docs/map/files-lib-5.md
