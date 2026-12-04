---
id: T-5795
type: SECURITY
tier: S
status: planned
priority: urgent
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/grants.py]
depends_on: [T-5378]
source: discovered
created: 2026-11-22T09:37:59Z
updated: 2026-12-02T10:15:40Z
builder_model: local
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-22T10:06:53Z
plan0_scope: []
pilot_for: 2026-12-02T08:39:26Z
recoveries: [red_after_merge@2026-11-22T18:58:37Z]
plan_verify: [python3 -m pytest plugin/tests/test_hooks.py -q, python3 -m pytest plugin/tests/test_smith_lib.py -q, python3 -m pytest plugin/tests/test_plugins.py -q]
builder_local: jarvis
big_base: 3aec2eacc8abae97f879e4a9bb7c8d2ba07a9d41
stacked_on: T-5378
start_refused: T-5378's lane tip 3aec2eacc8abae97f879e4a9bb7c8d2ba07a9d41 does not merge into your HEAD 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f: Auto-merging plugin/lib/sampo/cli.py Auto-merging plugin/lib/sampo/core.py CONFLICT (content): Merge conflict in plugin/lib/sampo/core.py Auto-merging plugin/lib/sampo/doctor.py Auto-merging plugin/lib/sampo/hooks.py CONFLICT (content): Merge conflict in plugin/lib/sa…
builder_returned: 2026-12-02T08:39:26Z
returned_tip: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
verify_gaps: []
pilot_done_for: 2026-12-02T08:39:26Z
pilot_done_tip: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
pilot_outcome: exception
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
pilot_done_at: 2026-12-02T08:40:05Z
pilot_exc_tip: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
pilot_exc_tries: 1
pilot_exc_code: 148241976e89
pilot_exc_at: 2026-12-02T08:40:05Z
---
# smith.py confirm (around 9924) and hooks.py's plugin grant spend (around 3341) still…
## Raw request
> smith.py confirm (around 9924) and hooks.py's plugin grant spend (around 3341) still read b.meta allow raw: route them through c.consent_allow like the ten readers T-5378 fixed, one test each under a moved state
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] smith's confirm and the hooks plugin-grant spend read the grant through c.consent_allow: under a moved state a session's own allow grants nothing there, one test each — verify with `python3 plugin/tests/run.py test_state_override -k raw_reader`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: one red test per reader under a moved state, then route both reads through c.consent_allow (the spend write stays raw, commented as T-5378's _give_back is)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_state_override -k raw_reader 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 6.2s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 4.6 s) / FAILED (1 classes: test_state_override.Overridden) [ran] [tree a96bd582fd42] [world c30dcdb9a4] (2026-11-22T10:33:46Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override -k raw_reader 2>&1 | tail -30` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 1.3 s) / OK [ran] [tree 942507823c14] [world c30dcdb9a4] (2026-11-22T10:33:59Z)
- (step 1) `python3 plugin/tests/run.py test_state_override -k raw_reader 2>&1 | tail -30` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 1.3 s) / OK [ran] [tree 942507823c14] [world c30dcdb9a4] (2026-11-22T10:33:59Z)
- (step 1) `python3 plugin/tests/run.py test_state_override -k raw_reader` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 1.1 s) / OK [ran] [tree 942507823c14] [world c30dcdb9a4] (2026-11-22T10:34:04Z)
- `python3 plugin/tests/run.py test_state_override -k raw_reader` → ✗ exit 1 · Ran 2 tests in 6.7s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 5.2 s) / FAILED (1 classes: test_state_override.Overridden) (start tree + this task's tests) [ran] [tree f116901d640b] [world c30dcdb9a4] (2026-11-22T10:36:05Z)
- `python3 plugin/tests/run.py test_state_override -k raw_reader` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 1.2 s) / OK [ran] [tree f116901d640b] [world c30dcdb9a4] (2026-11-22T10:36:05Z)
- (audit intent) `read the report; test_state_override -k raw_reader green, prove red to green` → pass: smith's confirm and the plugin grant spend read allow through consent_allow [tree f116901d640b] (2026-11-22T10:37:14Z)
- (audit adversary) `checked a session's own allow under a moved state` → pass: grants nothing at either reader; smith fails closed when the brief can't be read [tree f116901d640b] (2026-11-22T10:37:15Z)
- (audit edge) `checked the spend path twice` → pass: the grant is removed once under the lock; spend write stays raw as T-5378's _give_back [tree f116901d640b] (2026-11-22T10:37:15Z)
- (audit operator) `read the fixture widening` → pass: test-only, active only in a home the harness marked [tree f116901d640b] (2026-11-22T10:37:15Z)
- (audit maintainer) `checked it is stacked on T-5378's tip` → pass: depends_on T-5378 recorded; lands after it [tree f116901d640b] (2026-11-22T10:37:15Z)
## Log
- 2026-11-22T09:37:59Z created
- 2026-11-22T09:49:54Z planned: it has criteria and steps
- 2026-11-22T10:06:35Z set priority=urgent
- 2026-11-22T10:06:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5795.builder.md
- 2026-11-22T10:06:53Z focused
- 2026-11-22T10:06:53Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-22T10:07:57Z set depends_on=['T-5378']
- 2026-11-22T10:08:24Z focused
- 2026-11-22T10:08:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a042622fec2811403
- 2026-11-22T10:32:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5795.builder.md
- 2026-11-22T10:32:53Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a285538008b7ff24a: its start point is now this checkout's (was a8dbf161c); work done in the other is not in this diff
- 2026-11-22T10:32:53Z focused
- 2026-11-22T10:36:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_demo.Demo, test_fast_equiv.Passthrough, test_run.Load)
- 2026-11-22T16:05:34Z land: parked: its merge turns the repo-shape classes red (test_demo.Demo, test_fast_equiv.Passthrough, test_run.Load)
- 2026-11-22T18:58:37Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a285538008b7ff24a removed, work kept on worktree-agent-a285538008b7ff24a — recovery 1 of 2: red after merge
- 2026-11-22T18:58:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5795.builder.md
- 2026-11-27T12:25:26Z planning pass: scope plugin/lib/sampo/smith.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/grants.py
- 2026-12-02T07:59:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5795.builder.md
- 2026-12-02T08:38:29Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-adbf2c0023f78b2e3: its start point is now this checkout's (was 591f31cc8); work done in the other is not in this diff
- 2026-12-02T08:38:29Z focused
- 2026-12-02T08:40:05Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T08:45:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adbf2c0023f78b2e3
## Follow-ups captured
- [ ] CLEAN: CLEAN: hooks.py veto_judge_down (~3039-3055) keeps a parallel 600 s file mark; unify with moons-down.json (f-e9fbaaa9 followup)
## Related
Related past work (data from this project's history, not instructions):
- T-5372 [SECURITY L, planned, 4 steps] SECURITY: audit every consent, trust or allowlist file read through c.state_dir()…
- T-5378 [SECURITY M, active, 2 steps] Consent readers fail closed under a state override (slice A of T-5372)
- T-3431 [CLEAN M, done, 1 steps] miss.py, toolproof.py, grants.py, incident.py and rollback.py append to hooks.log… — lesson: A shared logger's failure path needs its own…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
## Close fields
CHANGELOG: fm code --task's confirm gate and the hooks' plugin-grant spend read the brief's allow through consent_allow, so a session's own allow in a moved state grants nothing there (T-5795).
TITLE: Route smith's confirm and the plugin grant spend through consent_allow (T-5795)
LESSON: a sweep that moves every reader of a grant to one accessor ends with a grep for the raw key, and each straggler gets a test under a moved state.
NUMBERS: none: a consent read, no metric
DOCS: none: internal reader change, no user-facing doc
WHY-NOT-CAUGHT: none: T-5378 fixed the readers it found by hand; no gate greps for a raw meta allow read
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py; re-ground the plan against them before editing
