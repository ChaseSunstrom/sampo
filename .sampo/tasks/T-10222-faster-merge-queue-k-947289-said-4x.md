---
id: T-10222
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:30:13Z
updated: 2026-12-03T18:36:56Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Faster merge queue (K-947289, said 4x)
## Raw request
> faster merge queue (K-947289, said 4x)
> CONTEXT: K-947289 reported again on 2026-11-05T04:50:01Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user said four times (2026-11-05) that finished lanes sit idle in the merge queue, asked how to raise the cap and speed up merges, and asked about merges in parallel. The cap half is a plain code fact: lanes.UNMERGED_MAX = 20 (the unmerged-lane refusal, the runner's back-pressure in serve.py, the hook's start check in hooks.py and big.py) and the land backlog bar (LAND_HOLD_TRAINS * train.BATCH_MAX = 16) are hard-coded constants, so SAMPO_UNMERGED_MAX and SAMPO_LAND_BACKLOG, which a night pass already sets when it briefs, change nothing; the user's 'increase the cap' has no knob and every briefing past 16 waiting lanes is refused or needs --why. Make both caps read an env knob (default unchanged, clamped, bad value falls back), route every caller through one function, and name the knob in the refusal text so the refusal says how to lift it. The parallel-train side is already built (stacked live trains T-5934) or captured (T-8231, T-8292, T-3137), so this task does not rebuild it. Reading 2 (ruled out): speed up the train's gate or add a new parallel merge engine, because that is the scope of T-8231 and T-8292 (their own measured numbers: a train is ~50 min of two gate runs) and a second engine here would collide with them in train.py. The real surface (land.log, 2026-12-02 to 12-03): lands finish 0 to 3 lanes per land while 'left for a hand close' reads 39 to 42 and 'parked' 1 to 12 each time; that pile is a separate cause and is captured as its own follow-up, not folded in.
## Assumptions (confidence)
## Acceptance criteria
- [ ] SAMPO_UNMERGED_MAX=3 makes lanes.unmerged_max() return 3 (default 20 when unset, empty, zero, negative or not a number), and the unmerged-lane refusal in the lane brief fires at 3 waiting lanes — verify with `python3 plugin/tests/run.py test_lanes -k unmerged_env`
- [ ] SAMPO_LAND_BACKLOG=5 makes lanes.land_backlog_cap() return 5 (default LAND_HOLD_TRAINS * train.BATCH_MAX when unset or invalid), and the land-backlog refusal fires past 5 waiting lanes — verify with `python3 plugin/tests/run.py test_lanes -k land_backlog_env`
- [ ] Every caller reads the function, not the constant: big.py, serve.py, hooks.py and lanes.py hold no bare UNMERGED_MAX read except its definition and the default inside unmerged_max(), and both refusal messages name their SAMPO_ knob — verify with `python3 plugin/tests/run.py test_lanes -k unmerged_callers`
- [ ] The existing cap tests and the runner's back-pressure test still pass unchanged — verify with `python3 plugin/tests/run.py test_lanes test_parallel`
## Non-goals
## Approach (options → choice → why)
Option 1: add unmerged_max() and land_backlog_cap() env readers in lanes.py next to the lane_checks() pattern (c.env_get, min/max clamp, bad value falls back to the default), switch the four UNMERGED_MAX call sites and the refusal text to them, keep the UNMERGED_MAX constant as the default so the tests that patch it still work; likely outcome: a one-line env change lifts either cap for the runner and the CLI, default behaviour identical, about 40 changed lines in 4 files plus tests. Option 2: use-what-exists: lane_checks()/shape_runs() in train.py already read a SAMPO_ knob the same way, so copy that exact shape rather than add a settings file or a new config verb; likely outcome: this is Option 1 done on that pattern, so the same code, no new config surface. Option 3: do-less: only document that the caps are constants; fails if the user wants the cap raised without editing code, which is the ask itself. Option 4: raise the constants (UNMERGED_MAX 20 to 60, LAND_HOLD_TRAINS 2 to 4); fails if the host cannot absorb that many unmerged lanes (T-3135 set 20 on purpose, and the load gate does not see unmerged lanes), and it is a permanent change nobody can turn back without a code edit. Choice 1 (80%): the knob keeps the safe default, gives the user the lever they asked for, reuses the proven env pattern, and stays out of train.py where T-8231 and T-8292 work.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_lanes.py: unmerged_env (env value, default, junk values), land_backlog_env, unmerged_callers (a grep over big.py, serve.py, hooks.py and lanes.py for a bare UNMERGED_MAX read, and the refusal text naming the knob); run each red on the start tree  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py add UNMERGED_ENV, LAND_BACKLOG_ENV, unmerged_max() and extend land_backlog_cap(): read c.env_get, int, clamp to 1..500, any ValueError or non-positive falls back to the default; unmerged_max() returns the module's UNMERGED_MAX when no env is set so mock.patch.object(slanes, 'UNMERGED_MAX', n) keeps working
3. [ ] Switch the call sites to unmerged_max(): lanes.py brief refusal and its urgent note, serve.py runner back-pressure, hooks.py start check, big.py merging check; add 'raise it with SAMPO_UNMERGED_MAX=N' and 'SAMPO_LAND_BACKLOG=N' to the two refusal messages
4. [ ] Run test_lanes and test_parallel green, then add one line to the docs section that lists the SAMPO_ knobs (find it with grep SAMPO_LANE_CHECKS docs plugin/docs), and capture the 'left for a hand close' pile (39 to 42 lanes per land in land.log) as its own discovered task with the numbers
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k unmerged_env` → ✗ exit 1 · run.py: no test matches test_lanes with -k unmerged_env [ran] [world c30dcdb9a4] (2026-12-03T18:36:56Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k land_backlog_env` → ✗ exit 1 · run.py: no test matches test_lanes with -k land_backlog_env [ran] [world c30dcdb9a4] (2026-12-03T18:36:56Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k unmerged_callers` → ✗ exit 1 · run.py: no test matches test_lanes with -k unmerged_callers [ran] [world c30dcdb9a4] (2026-12-03T18:36:56Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes test_parallel` → ✗ exit 124 · not run class: test_lanes.LaneStart.test_the_builder_contract_names_lane_start / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T18:36:56Z)
## Log
- 2026-12-02T22:30:13Z created
## Follow-ups captured
