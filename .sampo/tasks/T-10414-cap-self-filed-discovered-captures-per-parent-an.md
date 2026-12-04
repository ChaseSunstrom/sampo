---
id: T-10414
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:42Z
updated: 2026-12-03T15:39:26Z
asked: derived
rival_at: 2026-12-03T15:39:02Z
rival_split: true
---
# Cap self-filed discovered captures per parent and age-order the plan pass (arrival is 3-4x service)
## Raw request
> Cap self-filed discovered captures per parent and age-order the plan pass (arrival is 3-4x service)
## Interpretation
Reading 1 (chosen): stop the queue growing by bounding discovered captures per parent (one open batch task, a second finding folds into it), auto-dropping follow-ups whose parent closed or whose files changed, and planning oldest-first within a 48 h age budget, reporting closed/created per day. Reading 2 (ruled out): raising the daily allowance or only triaging items older than 14 days (T-5722 raised the allowance; T-8668 triages and never drops), because arrival is 3-4x service and a bigger allowance or a slower sweep adds to the pile.
## Assumptions (confidence)
## Acceptance criteria
- [ ] At most one open discovered capture per parent; a follow-up whose parent closed or whose scope files changed is dropped with a logged reason — verify with `python3 plugin/tests/run.py test_capture -k DiscoveredPerParentCap`
- [ ] No captured task is older than 48 h without a plan or a drop; the plan pass is oldest-first; closed/created per day is reported — verify with `python3 plugin/tests/run.py test_capture -k PlanAgeBudget`
## Non-goals
## Approach (options → choice → why)
Option 1: cap at the filing point (_file_deferred and the capture path fold a second open discovered item per parent into the first) plus a sweep that drops stale follow-ups and an oldest-first plan order in serve._plan_group; likely outcome: arrival falls and the backlog drains within 48 h. Option 2: use-what-exists: lower DAILY_MAX in triggers.allowance and rely on T-8668's 14-day triage; likely outcome: slows arrival but leaves the 4,500 open and never drops dead follow-ups. Option 3: do-less: only age-order the plan pass; fails if arrival stays 3-4x service, since the queue still grows. Option 4: drop every discovered capture older than 48 h unplanned; fails if real findings are lost with no parent check. Choice 1 (80%): it bounds arrival and drains the backlog, and a drop needs a closed parent or changed files, so real findings are kept.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first (test_capture DiscoveredPerParentCap, PlanAgeBudget) with fixture parents, closed parents, changed scope and aged captures  <- CURRENT
2. [ ] In plugin/lib/sampo/lanepilot.py _file_deferred and plugin/lib/sampo/eco.py: one open batch task per parent, fold a second finding into it, auto-drop follow-ups whose parent closed or whose files changed, each with a logged reason
3. [ ] In plugin/lib/sampo/serve.py _plan_group and _plan_backlog: order captured tasks oldest-first with a per-tick plan budget so each is planned or dropped within 48 h; report closed/created per day
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_capture -k DiscoveredPerParentCap` → ✗ exit 1 · run.py: no test matches test_capture with -k DiscoveredPerParentCap [ran] [world c30dcdb9a4] (2026-12-03T15:39:26Z)
- (ac 2) `python3 plugin/tests/run.py test_capture -k PlanAgeBudget` → ✗ exit 1 · run.py: no test matches test_capture with -k PlanAgeBudget [ran] [world c30dcdb9a4] (2026-12-03T15:39:26Z)
## Log
- 2026-12-03T15:37:42Z created
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: in Sampo’s planning loop, `discovered` captures that are also `self_filed` may accumulate under one `parent`; cap how many per parent enter the `plan pass`, then order that pass by capture age (oldest first) because discovery arrival exceeds service 3–4×. Turns on `plugin/lib/sampo/lan…
- Alternative: enforce the cap at capture intake in `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py`, where self-filed/discovered events are recorded, rejecting or deferring over-limit children before they become plan candidates. Turns on hook/guard capture acceptance.
- Alternative: expose the cap and age order as a user-visible FM lane in `plugin/lib/fmcli.py` and `mods/sampo-ui`, changing what `fm` reports or edits rather than core acceptance. Turns on CLI/UI lane rendering of `plan` and `parent` groups.
- Alternative: treat “arrival is 3-4x service” as a bench/e2e requirement: add a bursty discovery scenario to `plugin/tests/bench_hooks.py` or `plugin/tests/e2e/roundtrip.py` proving the cap and oldest-first plan pass under load. Turns on bench fixtures and assertions.
Approaches:
- Add a per-parent quota before plan selection: group `self_filed` and `discovered` captures by `parent_id` in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py`, keep at most N per parent for the pass, and stable-sort by `created_at`/`filed_at` ascending plus id. Turns on `plan_pass` candidat…
- Persist or derive counts in durable state so the cap survives replays: store `self_filed_discovered_by_parent` counters or derive them from capture rows in `plugin/lib/sampo/core.py`, updating when captures are accepted, completed, or expired. Turns on replay-safe `fm replay` behavior.
- Push admission control to the source path: when `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py` sees a new self-filed discovered capture, check the parent’s current plan-eligible count and mark overflow `deferred`/`queued` instead of inserting it into `plan`. Turns on intake admission contro…
- Make age order deterministic for the plan pass: sort by oldest `filed_at` or `created_at`, with explicit tie-breakers, not by hook arrival order, and assert in `plugin/tests/test_accept_harness.py` or `plugin/tests/test_accept_check.py` that a 3–4× burst leaves the oldest accepted items first. Turn…
Failure modes:
- The cap is applied after `plan_pass` already selects or emits work in `plugin/lib/sampo/core.py`, so overflow self-filed captures still consume the pass before being dropped or deferred.
- Parent grouping uses the wrong key (`source_id`, `lane`, or task parent) in `plugin/lib/sampo/lanes.py`, so the cap leaks across parents or starves one parent while another exceeds N.
- Age order sorts on hook/event time rather than capture age or filed age, causing a burst of newly discovered self-filed captures to jump ahead of older deferred captures.
- Self-filed/discovered detection is incomplete in `plugin/lib/fmguard.py` or `plugin/lib/sampo/hooks.py`, capping ordinary discovered captures or allowing non-self-filed captures to bypass the per-parent limit.
## Dissent
- [x] rival reading: Most likely: in Sampo’s planning loop, `discovered` captures that are also `self_filed` may accumulate under one `parent`; cap how many per parent enter the `plan pass`, then order that pass by capture age (oldest first) because discovery arrival exceeds service 3–4×. Turns on `plugin/lib/sampo/lan… — answered: adopted: the plan pass takes captured tasks oldest-first with explicit id tie-break and a per-parent quota, in serve._plan_group
- [x] rival reading: Alternative: enforce the cap at capture intake in `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py`, where self-filed/discovered events are recorded, rejecting or deferring over-limit children before they become plan candidates. Turns on hook/guard capture acceptance. — answered: rejected: hooks.py and fmguard.py do not file captures; the filing points are lanepilot._file_deferred and cli capture, where the fold-into-open-item rule already lives, so the cap goes there
- [x] rival reading: Alternative: expose the cap and age order as a user-visible FM lane in `plugin/lib/fmcli.py` and `mods/sampo-ui`, changing what `fm` reports or edits rather than core acceptance. Turns on CLI/UI lane rendering of `plan` and `parent` groups. — answered: rejected: no UI lane or bench scenario is needed; counts derive from the capture rows on disk at each pass, so replay needs no counters, and the unit tests cover the burst case
- [x] rival reading: Alternative: treat “arrival is 3-4x service” as a bench/e2e requirement: add a bursty discovery scenario to `plugin/tests/bench_hooks.py` or `plugin/tests/e2e/roundtrip.py` proving the cap and oldest-first plan pass under load. Turns on bench fixtures and assertions. — answered: rejected: no UI lane or bench scenario is needed; counts derive from the capture rows on disk at each pass, so replay needs no counters, and the unit tests cover the burst case
- [x] rival approach: Add a per-parent quota before plan selection: group `self_filed` and `discovered` captures by `parent_id` in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py`, keep at most N per parent for the pass, and stable-sort by `created_at`/`filed_at` ascending plus id. Turns on `plan_pass` candidat… — answered: adopted: the plan pass takes captured tasks oldest-first with explicit id tie-break and a per-parent quota, in serve._plan_group
- [x] rival approach: Persist or derive counts in durable state so the cap survives replays: store `self_filed_discovered_by_parent` counters or derive them from capture rows in `plugin/lib/sampo/core.py`, updating when captures are accepted, completed, or expired. Turns on replay-safe `fm replay` behavior. — answered: rejected: no UI lane or bench scenario is needed; counts derive from the capture rows on disk at each pass, so replay needs no counters, and the unit tests cover the burst case
- [x] rival approach: Push admission control to the source path: when `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py` sees a new self-filed discovered capture, check the parent’s current plan-eligible count and mark overflow `deferred`/`queued` instead of inserting it into `plan`. Turns on intake admission contro… — answered: rejected: hooks.py and fmguard.py do not file captures; the filing points are lanepilot._file_deferred and cli capture, where the fold-into-open-item rule already lives, so the cap goes there
- [x] rival approach: Make age order deterministic for the plan pass: sort by oldest `filed_at` or `created_at`, with explicit tie-breakers, not by hook arrival order, and assert in `plugin/tests/test_accept_harness.py` or `plugin/tests/test_accept_check.py` that a 3–4× burst leaves the oldest accepted items first. Turn… — answered: adopted: the plan pass takes captured tasks oldest-first with explicit id tie-break and a per-parent quota, in serve._plan_group
