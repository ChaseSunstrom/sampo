---
id: T-5245
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/capclass.py, plugin/lib/fmcapclass.py, plugin/tests/test_capclass.py, MASTER.md, docs/map/files-lib-3.md]
depends_on: [T-5011]
source: user
created: 2026-11-19T06:13:01Z
updated: 2026-11-25T17:42:27Z
parent: T-4324
big_key: classify
big_sig: 5934ad0d
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5245
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T17:04:05Z
plan0_scope: [plugin/lib/sampo/capclass.py, plugin/lib/fmcapclass.py, plugin/tests/test_capclass.py]
review_tree: a391b5fe26ea
changes_asked: aa5b8e8f6e3398c0a
changes_asked_at: 2026-11-25T17:11:29Z
changes_asked_tree: a391b5fe26ea
ptier: normal
ptier_why: claimed M; 5 files; 394 changed lines; no linked test for plugin/lib/fmcapclass.py, plugin/lib/sampo/capclass.py
verified: strong
unproven: [docs]
---
# Capture classifier: type and tier from one models.decide call each, the tag of the user first, the rule under the bar
## Raw request
> Child classify of T-4324 (Placed at capture): Capture classifier: type and tier from one models.decide call each, the tag of the user first, the rule under the bar
## Interpretation
T-4324's Design, the interfaces this child touches:
- none names its files: read T-4324's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] classify gives a tagged type and a passed tier with backend user and no model call; the rule (FEATURE, guess_tier of the chosen type) when no backend answers or the use is in shadow; a live use answer above the bar with its backend and probability, asked when intake-type or steward-intake-type is live; the rule answer kept beside a model answer and the unspent deadline returned; the rule again when a backend raises, runs past the deadline or the project is sensitive — verify with `python3 plugin/tests/run.py test_capclass`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/capclass.py: classify(p, text, type_, tier, backends, timeout) over models.decide for intake-type then intake-tier with models.shadow_uses() choices, asked only when models.live(p, use) or models.live(p, steward-use), backends from models.own_backends, one shared deadline, a reason per part, the rule answer kept and the time left returned
2. [x] plugin/tests/test_capclass.py: user tag, passed tier, no backend, shadow use, live use and live steward use with a stub backend, raising and slow backends, sensitive project, rule kept, time left
## Resume here
<!-- auto -->
- 2026-11-25T17:13:26Z steps 2/2 done
- git: foreman/T-5245; 5 uncommitted: MASTER.md, docs/map/files-lib-3.md, plugin/lib/fmcapclass.py, plugin/lib/sampo/capclass.py, plugin/tests/test_capclass.py
- touched since last checkpoint: plugin/lib/sampo/capclass.py, plugin/tests/test_capclass.py
## Docs impact
MASTER.md fmcapclass bullet; docs/map/files-lib-3.md fmcapclass line (both in the widened scope)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_capclass` → exit 0 · Ran 0 tests in 12.3s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 17 more green in the cache / OK [ran] [tree a391b5fe26ea] [world c30dcdb9a4] (2026-11-25T17:07:43Z)
- (step 2) `python3 plugin/tests/run.py test_capclass` → exit 0 · Ran 17 tests in 2.7s (1 jobs, 16 at a time; slowest: Classify 1s; cpu 1.6 s) / OK [ran] [tree a391b5fe26ea] [world c30dcdb9a4] (2026-11-25T17:07:49Z)
- (step 1) `python3 plugin/tests/run.py test_capclass` → exit 0 · Ran 20 tests in 3.3s (1 jobs, 16 at a time; slowest: Classify 2s; cpu 1.8 s) / OK [ran] [tree 8a6ec051d3be] [world c30dcdb9a4] (2026-11-25T17:12:54Z)
- (step 2) `python3 plugin/tests/run.py test_capclass` → exit 0 · Ran 20 tests in 3.1s (1 jobs, 16 at a time; slowest: Classify 2s; cpu 1.8 s) / OK [ran] [tree 8a6ec051d3be] [world c30dcdb9a4] (2026-11-25T17:12:58Z)
- (audit intent) `fm-reviewer pass on the brief, read against the T-4324 interface` → Criteria met by unit tests with stubs. No caller yet: wiring into cmd_capture is a later child (T-6458 captured). Docs sentence corrected to the fixed behaviour. [tree 8a6ec051d3be] (2026-11-25T17:13:02Z)
- (audit adversary) `fm-reviewer pass + code read: tags checked before any model; prompt redacted and repr-quoted; no shell/path/URL sink` → ok: a model answer cannot override a tag; the only exec-free path, no secrets read beyond meta sensitivity [tree 8a6ec051d3be] (2026-11-25T17:13:03Z)
- (audit edge) `fm-reviewer pass; each finding read in code, fixed test-first: corrupt models.json / meta.json, p None, backends probed only when live; 20 tests green` → fixed: 4 (corrupt config x2, no project, lazy backends); skipped with follow-ups T-6458 and T-5127: shadow ref, shadow task id; late booking after deadline is documented, not gated [tree 8a6ec051d3be] (2026-11-25T17:13:03Z)
- (ac 1) `python3 plugin/tests/run.py test_capclass` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:12:58Z [ran] [tree 8a6ec051d3be] [world c30dcdb9a4] (2026-11-25T17:14:16Z)
- (audit edge) `fm-reviewer (intent, adversary, edge) on the brief; 8 findings verified in code, 4 fixed test-first, 2 follow-ups captured, the rest recorded as skipped with a why; 20 tests green at the final tree` → 4 fixed, 3 follow-ups or documented; late-booking note kept [tree 8a6ec051d3be] (2026-11-25T17:14:16Z)
- (audit edge) `fm-reviewer (intent, adversary, edge) on the brief; 8 findings verified in code, 4 fixed test-first, 2 follow-ups captured, the rest recorded as skipped with a why; 20 tests green at the final tree` → 4 fixed, 3 follow-ups or documented; late-booking note kept [tree 8a6ec051d3be] (2026-11-25T17:14:52Z)
## Log
- 2026-11-19T06:13:01Z created
- 2026-11-19T06:19:39Z set depends_on=['T-5011']
- 2026-11-25T17:03:56Z lane: ~/.claude/foreman.lanes/T-5245 on foreman/T-5245
- 2026-11-25T17:04:05Z focused
- 2026-11-25T17:04:05Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T17:04:10Z focused
- 2026-11-25T17:07:24Z set scope=['plugin/lib/sampo/capclass.py', 'plugin/lib/fmcapclass.py', 'plugin/tests/test_capclass.py', 'MASTER.md', 'docs/map/files-lib-3.md']
- 2026-11-25T17:07:24Z scope widened to MASTER.md and docs/map/files-lib-3.md: each new module brings its MASTER bullet and docs map line in its lane (T-4324 decision)
- 2026-11-25T17:15:00Z affected tests waived: worker lane: the affected set is 110 test files (~3174 s, over the 1500 s close limit); the 20 test_capclass tests ran green on this tree (FOREMAN_NO_TEST_CACHE=1), and the next full gate or train cov
- 2026-11-25T17:15:16Z done
- 2026-11-25T17:15:23Z committed 9819dcc0d (6 files)
- 2026-11-25T17:42:27Z lane removed: ~/.claude/foreman.lanes/T-5245 (branch foreman/T-5245 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5246 [FEATURE M, planned, 2 steps] Child placement: place_capture offers an open big task and keeps the model answer it got
- T-5123 [FEATURE M, planned, 2 steps] Steward gate pick: the gate head adds a review lens the rules miss, never removes one
- T-5121 [FEATURE M, active, 2 steps] Steward labels: training rows for every decision from what actually happened
- decision 2026-11-10: T-4105, T-4106, T-4107 stay separate from T-4109 rather than one batch: T-4105's one-call classifier at capture is the seam the steward's tier-1 hea…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Lessons
- A use the caller does not ask yet still needs its corrupt-config, no-project and deadline paths tested: the reviewer found three raises the stubs never reached
## Files touched
- plugin/lib/sampo/capclass.py
- plugin/tests/test_capclass.py
- plugin/lib/fmcapclass.py
- MASTER.md
- docs/map/files-lib-3.md
