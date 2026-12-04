---
id: T-5124
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_base.py, plugin/lib/fmsteward_base.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/lake.py, plugin/tests/test_steward_base.py]
depends_on: [T-5120, T-5121, T-5012]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-27T13:57:21Z
parent: T-4315
big_key: base
big_sig: 8142c769
harness_plan: big
batched_in: T-6777
---
# Steward shared model: a new project answers at once from every project on this machine
## Raw request
> Child base of T-4315 (The steward): Steward shared model: a new project answers at once from every project on this machine
## Interpretation
T-4315's Design, the interfaces this child touches:
- relies on: T-5012 (in flight, lane) steward core: plugin/lib/sampo/steward.py classify and train for type and tier, features(title, raw) over 4096 crc32 buckets, _bayes, subs() and the sampo steward verb that runs steward_SUB.run(p, args) for any other sub, weights in the project state research/models/steward.json
- interface: steward_base: shared weights per head in the machine Sampo state dir (c.state_dir), never in a repo; lake.py gives projects() (the sensitive and opt-out filter collect uses today) so steward_base reads steward_labels.rows only for kept projects; blend: project head share n/(n+K), shared head the rest, priors when neither exists
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo steward train --shared trains each head over the projects lake.projects() keeps into the machine state dir and never a repo; a project with no finished tasks classifies from the shared model, one with history leans on its own rows by share n/(n+K); a sensitive or opted-out project rows never enter the shared weights — verify with `python3 plugin/tests/run.py test_steward_base`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/lake.py: projects(projects=None) returns the kept projects (the sensitive and lake_optout filter collect runs today), and collect uses it, its rows unchanged  <- CURRENT
2. [ ] plugin/lib/sampo/steward_base.py: steward_labels.rows over lake.projects() to per-head shared weights, the blend order project then shared then priors, load bounded and cached per process, run(p, args) trains or shows the shared weights
3. [ ] plugin/lib/sampo/steward.py: classify blends the shared model between the project model and the priors; train --shared calls steward_base
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:18Z set depends_on=['T-5120', 'T-5121', 'T-5012']
- 2026-11-26T01:51:12Z batched into T-6777
## Follow-ups captured
- [ ] FIX: land the T-5012 steward (plugin/lib/sampo/steward.py) onto main, then remove the over-matching priors: break* perf* token* fast* lag* (worktree-wf_74025eec-7af-10 @ b962fff2e; T-5012 close dd3f2fc1f is not on main) (f-3484e2d7 discovered)
