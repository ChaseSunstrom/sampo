---
id: T-10177
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-02T19:19:39Z
updated: 2026-12-02T19:20:53Z
asked: derived
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-12-02T19:19:44Z
plan0_scope: []
ptier: risky
ptier_why: sensitive: .claude/settings.local.json; hook, guard, schema or migration path: .claude/settings.local.json
verified: strong
---
# Lead sessions on the 1M context window, compacting at 750k
## Raw request
> Lead sessions on the 1M context window, compacting at 750k
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the foreman local settings pin claude-opus-5-5[1m] like the user settings — verify with `jq -e '.model == "claude-opus-5-5[1m]"' .claude/settings.local.json`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Set model claude-opus-5-5[1m] in .claude/settings.local.json
## Resume here
## Docs impact
## Verification evidence
- (step 1) `jq -e '.model == "claude-opus-5-5[1m]"' .claude/settings.local.json` → exit 0 · true [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T19:20:26Z)
- (ac 1) `jq -e '.model == "claude-opus-5-5[1m]"' .claude/settings.local.json` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T19:20:26Z [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T19:20:49Z)
- (audit adversary) `self: read both settings files whole, edited only model (and the user file's window keys), validated with jq` → the diff changes only the model string; permissions, hooks, enabledPlugins and modelSettings are untouched (jq read back), and modelSettings keyed claude-opus-5-5 still matches the [1m] spelling per the schema [tree 92d9ea0cbe9d] (2026-12-02T19:20:49Z)
- (audit operator) `self: read both settings files whole, edited only model (and the user file's window keys), validated with jq` → setup.lead_window writes autoCompactWindow=120000 only when the key is absent; the explicit 1000000 keeps a later sampo setup from capping the user's window [tree 92d9ea0cbe9d] (2026-12-02T19:20:49Z)
- (audit self) `self: read both settings files whole, edited only model (and the user file's window keys), validated with jq` → no findings [tree 92d9ea0cbe9d] (2026-12-02T19:20:49Z)
## Log
- 2026-12-02T19:19:39Z created
- 2026-12-02T19:19:44Z focused
- 2026-12-02T19:19:44Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-12-02T19:20:53Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6823 [FEATURE M, active, 4 steps] Batch: Local models first for review chores. T…; Accounts as a pool: Sampo knows each Cl… — lesson: A usage limit must fail over in e…
- T-6342 [PERFORMANCE M, done, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extract…
- decision 2026-11-25: [costly] Lead compaction window back to Sampo's own 200k at 70% (was the user's 400k at 75%, set on purpose 2026-10-30 as 1M): the lead re-read 193k…
- T-6310 [PERFORMANCE M, done, 3 steps] Lead context per turn averaged 184k tokens in kith (26,522 Opus turns; cache reads $2,421, 37% of its usage). Cut the fixed part ea…
## Lessons
- A user's window choice needs autoCompactWindow set explicitly, or sampo setup's lead_window adds 120000 on its next run
## Files touched
- .claude/settings.local.json
