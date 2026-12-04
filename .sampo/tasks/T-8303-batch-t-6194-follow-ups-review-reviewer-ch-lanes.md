---
id: T-8303
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/replay.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/tests/test_replay.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/tests/test_guard_git.py]
depends_on: []
source: followup
created: 2026-11-29T23:25:34Z
updated: 2026-12-03T07:11:49Z
asked: derived
batch: [T-6203, T-7331, T-7436, T-8060]
inferred_deps: [T-5860, T-5881]
inferred_why: T-5860: named in its request; T-5881: named in its request
---
# Batch: T-6194 follow-ups: review() reviewer ch…; lanes._record_refused swallows LockTime…; U3 observable: under a short…
## Raw request
> T-6203: T-6194 follow-ups: review() reviewer children and replay.py's env lack PYTHONDONTWRITEBYTECODE (they can still plant __pycache__); the fixer-answer redaction slice (20000 chars) can miss a secret straddling the cut; _clear_scratch_repos' tracked-file refusal branch has no test
> (a follow-up captured on T-6194)
> T-7331: lanes._record_refused swallows LockTimeout/OSError, so a refused start with no record is classed busy and held, not blocked (serve.py:944, T-7244 review edge lens); and c.redact keeps control characters, so text that is only redacted can still carry terminal escapes: sweep callers that print redacted git stderr
> (a follow-up captured on T-7190)
> T-7436: U3 observable: under a short hook budget the refusal and plan gate still print and only the optional card note is skipped (T-5881 has the speed criterion only; found by the T-6003 review)
> (a follow-up captured on T-6003)
> T-8060: headless push refusal is a prefix deny list only: the guard's git check (fmguard _check_git) refuses tag, force and default-branch pushes, not a plain lane-branch push, so a headless run can push a non-default branch through a spelling the deny list misses (/usr/bin/git, env, git --no-pager, git -c k=v)
> (a follow-up captured on T-5860)
## Interpretation
Reading 1 (chosen): four open follow-ups (T-6203 from T-6194, T-7331 from T-7190, T-7436 from T-6003, T-8060 from T-5860) planned as one batch: one plan, one red-first test set written together, each member keeps its own criterion, closed done in T-8303. Reading 2: each member as its own task; ruled out, four plans and four gate runs for small edits that overlap in the same few modules. Reading 3: fix only the members still open on trunk; the T-6203 review-children part is already on trunk (ideas.child_env sets PYTHONDONTWRITEBYTECODE and test_child_launch.py:211 pins it), so only its replay, redaction and tracked-file test parts remain and the plan covers just those.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6203 done: replay mutant runs get PYTHONDONTWRITEBYTECODE=1; a secret straddling the 20000-character fixer-answer cut is redacted; the tracked-file refusal branch of _clear_scratch_repos has a test that keeps the file — verify with `python3 plugin/tests/run.py test_replay.Replay test_lanepilot.FixAnswerKept test_lanepilot.ClearNested`
- [ ] T-7331 done: a LockTimeout or OSError while recording a refused start retries, then leaves the task blocked with the refusal text (not classed busy and held); the refusal text is plain as well as redacted — verify with `python3 plugin/tests/run.py test_lanes.StartRefusalRecord`
- [ ] T-7436 done: past the hook deadline the guard refusal and the plan-gate text still print, and only the optional card note is skipped — verify with `python3 plugin/tests/run.py test_hooks.HookDeadline`
- [ ] T-8060 done: a git push from a confined caller is refused whatever the spelling (/usr/bin/git, env git, git --no-pager, git -c k=v) and any branch, not only tag, force or default-branch pushes — verify with `python3 plugin/tests/run.py test_guard_git.GitChannels`
## Non-goals
## Approach (options → choice → why)
1) fix in the owner: fix each member in the module that owns it (replay.py env for the mutant runs, lanepilot._answer for the redaction cut, lanes._record_refused for the record write, hooks.py PreToolUse for the optional notes, fmguard._check_git for the push check). Likely outcome: four small local diffs, each with its own red test; fails if a member needs state the module does not record (the refusal record cannot be written at all). 2) shared helper: one new helper for redaction, argv normalisation and bytecode env, imported by all five modules. Likely outcome: a new import path and more churn than the bugs justify. 3) capture only: capture the four as follow-ups and leave them open. Likely outcome: the guard bypass (T-8060, a headless push through /usr/bin/git or env) stays open, which is a security gap. 4) use what exists: put the T-8060 push refusal into the existing _builder_check path, which already refuses confined callers' writes, instead of a new branch in _check_git; and reuse the lane lock's existing timeout-retry helper for the T-7331 record write instead of a new retry loop. Fewer new guard code paths. Likely outcome: push refusal is coupled to builder checks, so a later change to builder checks also changes push refusal. 5) do less: fix only T-8060 and T-6203 now and capture T-7331 and T-7436 as follow-ups. Likely outcome: the refusal record can still be silently dropped and the deadline note still breaks the refusal text. Choice 1 (80%): option 1 keeps each fix local to the owning code, and the guard bypass is a security gap that must close now, so option 3 is out; option 5 is out because it leaves a known silent drop open; option 4 is the fallback if the builder check proves to cover the push case.
## Risks and rollback
T-8060 narrows the guard for confined callers: a confined session that legitimately pushes would be refused; builders and the headless pilot never push (sampo ship is the push path, gated separately), so check the confined ctx flag before refusing. T-7331 retry adds a short wait inside a refusal path: keep it under the hook budget. T-7436 must not move the refusal or plan gate into the optional builders list. Rollback: revert the five source edits; the new tests are then red and must be removed with them.
## Execution prompt
## Steps
1. [ ] Red first: add one failing test per member, in test_replay.Replay (mutant run env), test_lanepilot.FixAnswerKept (secret across the cut), test_lanepilot.ClearNested (tracked file kept), test_lanes.StartRefusalRecord (lock timeout then blocked), test_hooks.HookDeadline (refusal and plan gate past a negative deadline), test_guard_git.GitChannels (/usr/bin/git, env and -c spellings from a confined ctx). Run only those new methods with -k; each must fail before the fix.  <- CURRENT
2. [ ] T-6203 and T-7331 fixes: replay.py sets PYTHONDONTWRITEBYTECODE for the mutant run it starts (restored after); lanepilot._answer redacts the whole bounded text before the cut, not a 10x slice; lanes._record_refused retries the write once and marks the task blocked on a second failure, and applies c.plain after c.redact on the refusal text.
3. [ ] T-7436 fix: in hooks.py PreToolUse, find where the refusal and plan-gate text are built (grep the plan gate message and the guard verdict path), keep them outside the optional builders loop, so only the cards builder is skipped when the deadline has passed.
4. [ ] T-8060 fix: fmguard._check_git strips the path from argv[0] and unwraps env and command before the name check (it returns [] for any name other than git today), and for a confined ctx refuses every git push, with a reason naming the confined caller.
5. [ ] Green: run the four criterion commands; each must pass, and the new tests must be the only changed expectations in their classes.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:34Z created
- 2026-12-01T03:48:02Z set scope=['plugin/lib/sampo/replay.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_replay.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_guard_git.py']
## Follow-ups captured
- [ ] FEATURE: T-7852 follow-up, LOW maintainer: plugin/lib/sampo/hooks.py:6867-6900 and plugin/lib/fmguard.py hot guard path changed (facts texts list, per-command _param_sets and _py_load_set calls in _state_walk) with no NUMBERS line; record a before/… (f-81e51897 discovered) — whole text: audits/T-8303.finding-81e51897.md
