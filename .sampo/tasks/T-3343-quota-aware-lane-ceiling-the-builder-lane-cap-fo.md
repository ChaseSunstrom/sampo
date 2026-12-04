---
id: T-3343
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T05:10:31Z
updated: 2026-12-03T18:42:45Z
---
# Quota-aware lane ceiling: the builder-lane cap follows the remaining 5-hour and weekly…
## Raw request
> Quota-aware lane ceiling: the builder-lane cap follows the remaining 5-hour and weekly window (cost.py window logic, fm cost forecast) instead of a fixed sampo lane max, so lanes widen when quota is ample and narrow before a limit hits mid-task. Field signal: Codex users report weekly limits draining fast; Anthropic raised 5-hour limits with Opus 5.5 (release watch 2026-11-06)
## Interpretation
Reading 1 (chosen): an opt-in auto mode of the builder cap (sampo lane max auto): the effective cap is the user's configured ceiling scaled down by how fast the 5-hour and weekly windows are projected to fill (budget.forecast), so lanes stay wide while quota is ample and narrow before a limit hits mid-task; sampo lane max N stays a fixed cap. Reading 2 (ruled out): the full 4 -> 8 -> 16 ramp gated on cost per lane, first-pass rate and p90 brief-to-merge, plus non-overlapping-file preference, in this one task, because those need measured baselines that land only after the cost fixes (the steer says so) and would make this L; the ramp is captured as a follow-up that feeds the same ceiling function.
## Assumptions (confidence)
## Acceptance criteria
- [ ] budget.quota_ceiling(base, windows) returns base when both windows project <=60% at reset or no reading stands, scales linearly down to 1 as the worse window projects to 100%+, never below 1 and never above base; builders_cap follows it only when meta builders is auto — verify with `python3 plugin/tests/run.py test_quota_ceiling`
- [ ] sampo lane max auto turns auto on, sampo lane max N returns to a fixed N, and sampo lane max prints the effective cap, the base and the narrowing window — verify with `python3 plugin/tests/run.py test_quota_ceiling`
## Non-goals
## Approach (options → choice → why)
Option 1: pure function budget.quota_ceiling(base, windows) plus builders_cap reading meta builders == 'auto'; likely outcome: one small tested seam, every existing cap check (lane brief, run pool, watchdog) follows with no new call sites. Option 2: use-what-exists: reuse budget.forecast() output (used, projected, full_at) as the only input, no new usage reader; likely outcome: no new statusline plumbing, fail-open when no reading stands. Option 3: do-less: only print a hint in sampo cost --forecast and leave the cap manual; fails if: the cap still hits a limit mid-task unattended, which is the request. Option 4: a daemon that rewrites meta builders every tick; fails if: a second writer races sampo lane max N and a stale value survives a crash. Choice 1+2 (80%): a pure function computed at read time cannot go stale, is trivially unit-testable, and reuses the forecast already shown by sampo cost --forecast.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_quota_ceiling.py first (red): pure-function cases (ample, mid, filling, unknown, stale, floor 1) and builders_cap with auto on and off  <- CURRENT
2. [ ] Add budget.quota_ceiling(base, windows) and wire lanes.builders_cap and the sampo lane max auto|N handler (base is the configured BUILDERS_MAX-bounded value, default 16 under auto); show cap, base and the narrowing window in the output
3. [ ] Help text and CHANGELOG line; capture the ramp (4, 8, 16 gated on cost per lane, first-pass rate, p90 brief-to-merge, and preferring lanes with disjoint files) as a follow-up task that calls the same ceiling
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_quota_ceiling` → ✗ exit 1 · run.py: no test matches test_quota_ceiling [ran] [world c30dcdb9a4] (2026-12-03T18:42:45Z)
- (ac 2) `python3 plugin/tests/run.py test_quota_ceiling` → ✗ exit 1 · run.py: no test matches test_quota_ceiling [ran] [world c30dcdb9a4] (2026-12-03T18:42:45Z)
## Log
- 2026-11-06T05:10:31Z created
- 2026-11-23T19:41:36Z steer (user 2026-11-23): as many builders as possible, but only once the cost fixes are in; the cap ramps 4 -> 8 -> 16 -> ... while cost per lane, first-pass rate and p90 brief-to-merge hold, steps back when any worsens, and prefers lanes whose files do not overlap. Measured 11-22..23: 464 briefed, 323 merged, brief->review done median 20 min (p90 70), review->merge median 11.5 min (p90 23).
## Follow-ups captured
