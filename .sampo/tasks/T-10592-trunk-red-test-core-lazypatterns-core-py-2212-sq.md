---
id: T-10592
type: FIX
tier: S
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T22:53:22Z
updated: 2026-12-04T00:31:41Z
asked: derived
builder: 2026-12-03T22:53:44Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_84177074-1e0-1
lane_branch: worktree-wf_84177074-1e0-1
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T22:53:59Z
plan0_scope: []
lane_started: 2026-12-03T22:54:19Z
reviewed_tip: 40d118a1e789bd4bb603b38d043ae74241735509
ptier: small
ptier_why: claimed S
accepted_tip: 40d118a1e789bd4bb603b38d043ae74241735509
accepted_at: 1796342503.8
lane_stop: merged 2026-12-04T00:31:31Z
---
# Trunk red: test_core.LazyPatterns: core.py:2212 SQUASH_LANDING is a module-level re.compile (T-6345), so importing the hook modules compiles a pattern; make it lazy like the others
## Raw request
> Trunk red: test_core.LazyPatterns: core.py:2212 SQUASH_LANDING is a module-level re.compile (T-6345), so importing the hook modules compiles a pattern; make it lazy like the others
## Interpretation
Reading 1 (chosen): test_core.LazyPatterns.test_lazy_importing_the_hook_modules_compiles_no_module_level_pattern is red on trunk edfdf46c83: core.py:2212 SQUASH_LANDING = re.compile(...) (added by b627661f79, T-6345) compiles at import, so every hook pays for it and the test lists core.py:2212. Make it lazy the way the module's other patterns are, keeping every reader. Reading 2 (ruled out): exempt the line in the test; the test exists so hooks stay fast.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_core.LazyPatterns is green on trunk — verify with `python3 plugin/tests/run.py test_core -k LazyPatterns`
## Non-goals
## Approach (options → choice → why)
Option 1: use core's own lazy-pattern helper for SQUASH_LANDING. likely outcome: green, readers unchanged. Option 2: use-what-exists: compile inside the one function that reads it. likely outcome: green if there is one reader. Option 3: do-less: allow-list the line. fails if: the hook speed rule loses its pin. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Make SQUASH_LANDING lazy the way core's other patterns are (the lazy() helper or a function-level compile), keeping every reader working
2. [x] Run test_core -k LazyPatterns, the tests that read SQUASH_LANDING, and test_docs test_left_out test_fast_equiv
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 1.7 s) / OK [ran] [tree f36bee11abe8] [world c30dcdb9a4] (2026-12-03T22:55:16Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 1.7 s) / OK [ran] [tree f36bee11abe8] [world c30dcdb9a4] (2026-12-03T22:55:16Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_84177074-1e0-1 && nice -n 15 python3 plugin/tests/run.py test_core -k LazyPatterns 2>&1 | tail -5` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 1.5 s) / OK [ran] [tree f36bee11abe8] [world c30dcdb9a4] (2026-12-03T23:47:57Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_84177074-1e0-1 && nice -n 15 python3 plugin/tests/run.py test_core -k LazyPatterns 2>&1 | tail -5` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 1.5 s) / OK [ran] [tree f36bee11abe8] [world c30dcdb9a4] (2026-12-03T23:47:57Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → ✗ exit 1 · Ran 3 tests in 8.9s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 7.0 s) / FAILED (1 classes: test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree f36bee11abe8] [world c30dcdb9a4] (2026-12-04T00:01:27Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 1.4 s) / OK · ran in lane .claude/worktrees/wf_84177074-1e0-1 [ran] [tree f36bee11abe8] [world c30dcdb9a4] (2026-12-04T00:01:27Z)
- (audit intent) `builder self-review at tip 40d118a1e7; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_core -k LazyPatterns OK 3 tests, red on start tree and green now (task prove); test_docs test_left_out test_fast_equiv OK 143 ran + 91 cached; readers core.py:2221 and cost.py:1515 use .search which lazy proxies [tree f36bee11abe8] (2026-12-04T00:01:34Z)
- (audit adversary) `builder self-review at tip 40d118a1e7; lead check: diff is one line, no guard/auth/exec code` → adversary: read the diff and lazy class core.py:174; pattern is a constant, no input reaches compile, no new surface [tree f36bee11abe8] (2026-12-04T00:01:34Z)
- (audit edge) `builder self-review at tip 40d118a1e7; lead check: lazy __getattr__ caches attr after first use` → edge: .search via __getattr__ works for both readers; empty/None subject handled by caller [tree f36bee11abe8] (2026-12-04T00:01:35Z)
## Log
- 2026-12-03T22:53:22Z created
- 2026-12-03T22:53:35Z set priority=urgent
- 2026-12-03T22:53:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10592.builder.md
- 2026-12-03T22:53:59Z focused
- 2026-12-03T22:53:59Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-03T22:54:14Z focused
- 2026-12-04T00:31:31Z merged worktree-wf_84177074-1e0-1 in merge train
- 2026-12-04T00:31:41Z land: close refused: T-10592 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10592, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ da60c794f16e 40d118a1e7 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10302 [FIX M, done, 3 steps] Trunk red: test_statusline_ui.StatuslineUi, test_profile.Profile, test_urge_is_no_task.Urge, test_core.LazyPatterns — lesson: a steer in a…
- T-5888 [FIX S, done, 2 steps] Trunk red: test_core.LazyPatterns (module-level patterns compiled at import in fmguard.py:6678, 6729, 6981 and hooks.py:4494-4499) and test…
- T-6067 [FIX S, done, 1 steps] Trunk red: test_core.LazyPatterns (module-level re.compile in core.py ~4591/4598/7810 and hooks.py) and test_plan_clock Creates/Rounds ('St…
- decision 2026-11-27: T-7377: the speed gate's rule (1) blocks only a spawn in a hook/guard file or at a hook-reach module's top level; others become notes, with the land…
