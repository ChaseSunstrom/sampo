---
id: T-8322
type: FEATURE
tier: L
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:56Z
updated: 2026-12-02T19:26:58Z
asked: derived
batch: [T-6861, T-6862, T-8116]
planned_by: run-plan
rival_at: 2026-12-01T05:34:04Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T13:23:38Z
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-12-02T13:23:43Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanes.py]
builder_model: haiku
review_tree: a8dffaf64ad2
ptier: risky
ptier_why: claimed L
verified: strong
deferred_to: T-10172
deferred_tree: a8dffaf64ad2
pilot_inputs: b2725626cddbdb38f10da3f61addf7141fb172894879c662aa739785059974d7
pilot_ok: [edge:b773e0cf7fbd2db3d96128e214ba513e0eddf505, operator:b773e0cf7fbd2db3d96128e214ba513e0eddf505]
pilot_relayed: 2026-12-02T14:07:05Z
pilot_outcome: accepted
pilot_reason: 
pilot_started: 1796221290
resolves: [changes_asked@2026-12-02T14:21:31Z, changes_asked@2026-12-02T14:23:04Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
recoveries: [run_unfinished@2026-12-02T15:01:00Z, run_unfinished@2026-12-02T16:25:32Z, run_unfinished@2026-12-02T17:15:00Z]
pilot_for: tip:b773e0cf7fbd2db3d96128e214ba513e0eddf505
pilot_done_for: tip:b773e0cf7fbd2db3d96128e214ba513e0eddf505
pilot_done_tip: b773e0cf7fbd2db3d96128e214ba513e0eddf505
pilot_done_at: 2026-12-02T15:22:43Z
pilot_exc_tip: b773e0cf7fbd2db3d96128e214ba513e0eddf505
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T15:22:43Z
reviewed_tip: a62844ebe14cdf231849b7899ab0560c688832de
accepted_tip: a62844ebe14cdf231849b7899ab0560c688832de
accepted_at: 1796237680.0
lane_stop: merged 2026-12-02T19:25:38Z
lane_stop_tip: e484edbc097dbded275288e82fcc4abfec9430d2
run_kept: ~/.claude/foreman.lanes/T-8322
resume_why: the lane pilot gave up resolving its park; open findings: LOW plugin/lib/smoke_web.cjs:64 (adversary): 68 / LOW plugin/lib/sampo/lanepilot.py:2079 (operator): 2084 / (tripwire): T-6861 and T-6862 are marked met with no test run; the report says 'Not run' and gives no command output. / (tripwire): T-8116 is marked partly verifiable, but the report never checks that devicePixelRatio is normalised or that screenshot-only review is the fallback. / +2 more findings (sampo task show T-8322)
resume_model: sonnet
parked_tip: a62844ebe14cdf231849b7899ab0560c688832de
parked_for: T-10131
---
# Batch: The lane pilot's judge of declined find…; The lane pilot's judge of declined find…; FEATURE: T-3755 UI gate beyo…
## Raw request
> T-6861: The lane pilot's judge of declined findings runs with the builder's environment (_fix_env: HEADLESS, PILOT_LANE, FOREMAN_DRIVE_TASK); give it the reviewer's read-only environment (lanepilot.judge_declines)
> T-6862: The lane pilot's judge of declined findings uses the 20-minute FIX_TIMEOUT: give it a short judge timeout (lanepilot.judge_declines)
> T-8116: FEATURE: T-3755 UI gate beyond the layout check: DOM and SVG box extraction for the headless browser and the design-lens reviewer pass on screenshots (check_layout alone runs only on boxes a builder passes in)
## Interpretation
Three members, one batch: T-6861 (the pilot's judge of declined findings should run with the reviewer's read-only environment, not the builder's), T-6862 (the judge should use a short timeout, not the 20-minute FIX_TIMEOUT), and T-8116 (DOM and SVG box extraction for the headless browser and the design-lens reviewer pass on screenshots). Facts read: T-6861 and T-6862 are already on trunk from T-8028 (commit b4ef67af09, merged 9357b03c28): judge_declines (lanepilot.py:1879) runs with ideas.child_env(read_only=True) at lanepilot.py:1913, not _fix_env (1766), with JUDGE_TIMEOUT = 5 min (lanepilot.py:820) against FIX_TIMEOUT = 20 min (lanepilot.py:813). So their criteria pin existing behaviour: each closes with its new test as evidence, and no code change is made for it unless the test is red. T-8116 is the only new feature. The ticket names check_layout, but no function of that name exists in plugin/lib (only a fixture name in plugin/tests/test_lanes.py:9512); the headless extraction that exists is plugin/lib/smoke_web.cjs (getBoundingClientRect at 354-386) and plugin/lib/sampo/design.py (1660). Reading 1 (chosen): one batch; the two judge members are pinned first (they may already pass), then T-8116 is built on the existing extraction with its own red test. Reading 2 (ruled out): T-8116 alone, with T-6861 and T-6862 closed as already done without a test; ruled out because the judge criteria need their own pinning test, and the batch is one plan read, one gate run and one review.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6861: the judge's child environment lacks HEADLESS, PILOT_LANE and FOREMAN_DRIVE_TASK and carries the read-only marker — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv`
- [x] T-6862: the judge's timeout is JUDGE_TIMEOUT, under FIX_TIMEOUT, and a timed-out judge is reported as unjudged — verify with `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout`
- [x] T-8116: DOM and SVG boxes are extracted with scroll and devicePixelRatio normalised, and the design-lens reviewer gets them beside the screenshot, with screenshot-only review as the fallback — verify with `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction`
## Non-goals
## Approach (options → choice → why)
1. use what exists: pin the judge's read-only environment and its short timeout with tests against judge_declines (they pass on trunk now, so they close with the test as evidence); for T-8116 extend the headless extraction that already exists, smoke_web.cjs for DOM boxes (getBoundingClientRect) and an SVG branch (getBBox), normalised for scroll offset and devicePixelRatio, and feed the boxes to the layout check that builder-supplied boxes use, then to the design-lens reviewer beside the screenshot. fails if: the read-only child environment drops a variable the judge needs to read the lane, so a judgment errors out; then the test names the variable and the allowlist gains it. likely outcome: the two judge tests go green on trunk and T-8116 is a new extraction with its own red test. 2. do less: close T-6861 and T-6862 on their tests and leave T-8116 as a follow-up; fails if: T-8116 is the feature the batch was filed for, so the batch closes without it. 3. a separate judge process with its own environment and timeout profile: fails if: the profile is a second path beside judge_declines that the existing tests do not cover; likely outcome: more churn for two constants already in place. rejected. Choice 1 (60%): the judge changes are already built and need only their pinning tests, and the extraction is a small extension of smoke_web.cjs. The 60% reflects that the trunk reads were made by grep and not run, and that the extraction's coordinate behaviour is untested.
## Risks and rollback
A judge that loses a read it needs fails closed: a declined finding is marked unjudged and the builder's decline stands unchecked, so the test asserts a judgment still returns. A short timeout that is reported as a rejected finding would look like a real verdict; the test asserts a timeout is reported as unjudged. DOM and SVG extraction that misses transformed, clipped or shadow-DOM nodes, or that mixes scroll offset and devicePixelRatio, puts boxes in the wrong space; the test pins coordinates from a fixed viewport and a scrolled page. Boxes captured before fonts load or before scroll resets do not match the screenshot; extraction runs after the same wait the screenshot uses. Rollback: revert the T-8116 commit, which disables the extraction and leaves screenshot-only review as it was; the judge tests need no revert.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-10000, T-5906, T-5907, T-6188, T-6239.
## Execution prompt
## Steps
1. [x] T-6861 and T-6862 (pin first): in plugin/tests/test_lanepilot_trigger.py add JudgeReadOnlyEnv (monkeypatch _run_claude, assert the env of judge_declines); in plugin/tests/test_lanes.py add JudgeShortTimeout (assert timeout is JUDGE_TIMEOUT and below FIX_TIMEOUT); run both -k lines; if green on trunk, close both with the tests as evidence and change no code
2. [x] T-8116 (red first): in plugin/tests/test_lanes.py add DomSvgBoxExtraction with a fixed viewport, a scrolled page and an SVG with a transform; run its -k line and confirm red
3. [x] T-8116 fix: extend plugin/lib/smoke_web.cjs to emit DOM boxes (getBoundingClientRect) and SVG boxes (getBBox), normalised for scroll and devicePixelRatio; feed them to the layout check for builder boxes and to the design-lens reviewer beside the screenshot, with screenshot-only review on extraction failure; re-run its -k line
4. [x] Run the full gates and the review once at close (not per step)
## Resume here
<!-- auto -->
- 2026-12-02T16:34:13Z steps 4/4 done
- git: foreman/T-8322; 0 uncommitted
- touched since last checkpoint: CHANGELOG.md, MASTER.md, docs/map/files-lib-4.md, docs/map/ops-4.md, plugin/lib/fmexamhard.py, plugin/lib/sampo/away.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/custompanels.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/examhard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py
- failures met: test_kalevala_gen0_seed.py:0: new blank line at eof.; 0. changelog line missing: a lane close needs --changelog "<what changed, for the user>" …; else add(where, `crawl error: ${e.message}`);
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv && python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 0s; cpu 1.4 s) / OK [ran] [tree 700498e6d89c] [world c30dcdb9a4] (2026-12-02T13:29:46Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 2.9s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 0s; cpu 1.7 s) / FAILED (1 classes: test_lanes.DomSvgBoxExtraction) [ran] [tree 60b52108b0bd] [world c30dcdb9a4] (2026-12-02T13:32:40Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction 2>&1 | grep -v "^ " | tail -25` → ✗ exit 1 · Ran 2 tests in 3.6s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.DomSvgBoxExtraction) [ran] [tree 532ecdfa3e43] [world c30dcdb9a4] (2026-12-02T13:33:07Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction 2>&1 | grep -v "^ " | tail -20` → ✗ exit 1 · Ran 2 tests in 4.0s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.3 s) / FAILED (1 classes: test_lanes.DomSvgBoxExtraction) [ran] [tree aad9ce4ee1d2] [world c30dcdb9a4] (2026-12-02T13:33:34Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → ✗ exit 1 · Ran 2 tests in 3.6s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.1 s) / FAILED (1 classes: test_lanes.DomSvgBoxExtraction) [ran] [tree aad9ce4ee1d2] [world c30dcdb9a4] (2026-12-02T13:33:41Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.1 s) / OK [ran] [tree 9108ac7a08e9] [world c30dcdb9a4] (2026-12-02T13:34:23Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.2 s) / OK [ran] [tree 8baa37cc81b1] [world c30dcdb9a4] (2026-12-02T13:45:30Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 103 tests in 101.2s (82 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ClosedUnmerged 2s; cpu 49.8 s; waited 80 s of 101 s wall for a slot (79%), 779 s summed over jobs; left free slots to others: a priority run 9 s of 101 s wall); 27 more green in the cache / OK [ran] [tree 8baa37cc81b1] [world c30dcdb9a4] (2026-12-02T13:47:12Z)
- (step 4) `python3 plugin/tests/run.py test_audit_run test_smoke test_smoke_profiles test_motion_verify test_lanepilot_fix` → exit 0 · Ran 7 tests in 18.2s (3 jobs, 14 at a time; slowest: SurfaceEvidence 1s, SmokeInABrowser 0s, ProfilesInABrowser 0s; cpu 15.0 s); 345 more green in the cache / OK [ran] [tree 8baa37cc81b1] [world c30dcdb9a4] (2026-12-02T13:47:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 1.4 s) / OK [ran] [tree 609956f42b19] [world c30dcdb9a4] (2026-12-02T13:54:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 0s; cpu 1.5 s) / OK [ran] [tree 609956f42b19] [world c30dcdb9a4] (2026-12-02T13:54:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.3 s) / OK [ran] [tree 609956f42b19] [world c30dcdb9a4] (2026-12-02T13:54:14Z)
- (audit intent) `pilot-suite trigger 130 OK; audit/smoke/motion/lanepilot-fix 345 OK; BaseTree+TaskBase OK; DomSvgBoxExtraction 2 OK (real Chromium via cached headless shell). Review rounds 1+2 (fm-reviewer): round 1 HIGH intent and MEDIUM scroll fixed; round 2 MEDIUM _NESTED test fixed; the rest captured. NUMBERS: none: the judge is off the hot path; smoke view cost unmeasured. AC3 reviewer half NOT met: the design lens does not read smoke's boxes (captured T-10051).` → HIGH open (design lens never reads smoke boxes); captured T-10051 [tree 609956f42b19] (2026-12-02T13:54:14Z)
- (audit adversary) `pilot-suite trigger 130 OK; audit/smoke/motion/lanepilot-fix 345 OK; BaseTree+TaskBase OK; DomSvgBoxExtraction 2 OK (real Chromium via cached headless shell). Review rounds 1+2 (fm-reviewer): round 1 HIGH intent and MEDIUM scroll fixed; round 2 MEDIUM _NESTED test fixed; the rest captured. NUMBERS: none: the judge is off the hot path; smoke view cost unmeasured. AC3 reviewer half NOT met: the design lens does not read smoke's boxes (captured T-10051).` → LOW pre-existing, judge reads builder lane; captured T-10052 [tree 609956f42b19] (2026-12-02T13:54:14Z)
- (audit edge) `pilot-suite trigger 130 OK; audit/smoke/motion/lanepilot-fix 345 OK; BaseTree+TaskBase OK; DomSvgBoxExtraction 2 OK (real Chromium via cached headless shell). Review rounds 1+2 (fm-reviewer): round 1 HIGH intent and MEDIUM scroll fixed; round 2 MEDIUM _NESTED test fixed; the rest captured. NUMBERS: none: the judge is off the hot path; smoke view cost unmeasured. AC3 reviewer half NOT met: the design lens does not read smoke's boxes (captured T-10051).` → MEDIUM fixed-position scroll fixed + tested; below-fold snap mismatch and BOX_CAP truncation captured; skip without Chromium accepted [tree 609956f42b19] (2026-12-02T13:54:14Z)
- (audit operator) `pilot-suite trigger 130 OK; audit/smoke/motion/lanepilot-fix 345 OK; BaseTree+TaskBase OK; DomSvgBoxExtraction 2 OK (real Chromium via cached headless shell). Review rounds 1+2 (fm-reviewer): round 1 HIGH intent and MEDIUM scroll fixed; round 2 MEDIUM _NESTED test fixed; the rest captured. NUMBERS: none: the judge is off the hot path; smoke view cost unmeasured. AC3 reviewer half NOT met: the design lens does not read smoke's boxes (captured T-10051).` → LOW box size per view captured; NUMBERS: none [tree 609956f42b19] (2026-12-02T13:54:14Z)
- (audit maintainer) `pilot-suite trigger 130 OK; audit/smoke/motion/lanepilot-fix 345 OK; BaseTree+TaskBase OK; DomSvgBoxExtraction 2 OK (real Chromium via cached headless shell). Review rounds 1+2 (fm-reviewer): round 1 HIGH intent and MEDIUM scroll fixed; round 2 MEDIUM _NESTED test fixed; the rest captured. NUMBERS: none: the judge is off the hot path; smoke view cost unmeasured. AC3 reviewer half NOT met: the design lens does not read smoke's boxes (captured T-10051).` → MEDIUM _NESTED test fixed; hand-written boxes test and marker tuple captured [tree 609956f42b19] (2026-12-02T13:54:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 1.5 s) / OK [ran] [tree f8f112b6951b0847939a9ee6df79b056c71db912] [world c30dcdb9a4] (2026-12-02T13:56:00Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 0s; cpu 1.4 s) / OK [ran] [tree f8f112b6951b0847939a9ee6df79b056c71db912] [world c30dcdb9a4] (2026-12-02T13:56:00Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 2 tests in 3.3s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.1 s) / OK [ran] [tree f8f112b6951b0847939a9ee6df79b056c71db912] [world c30dcdb9a4] (2026-12-02T13:56:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f8f112b6951b] (2026-12-02T14:02:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f8f112b6951b] (2026-12-02T14:02:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f8f112b6951b] (2026-12-02T14:02:12Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f8f112b6951b] (2026-12-02T14:02:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 6.1s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 5.8 s) / OK [ran] [tree 8b3cd31eeb9269108f41a6a6522479af882b7ba5] [world c30dcdb9a4] (2026-12-02T14:06:39Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 0s; cpu 1.3 s) / OK [ran] [tree 8b3cd31eeb9269108f41a6a6522479af882b7ba5] [world c30dcdb9a4] (2026-12-02T14:06:39Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 1.9 s) / OK [ran] [tree 8b3cd31eeb9269108f41a6a6522479af882b7ba5] [world c30dcdb9a4] (2026-12-02T14:06:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8b3cd31eeb92] (2026-12-02T14:07:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8b3cd31eeb92] (2026-12-02T14:07:00Z)
- (audit intent) `fm audit run (findings deferred to T-10055)` → ok [tree 8b3cd31eeb92] (2026-12-02T14:07:01Z)
- (audit adversary) `fm audit run (findings deferred to T-10055)` → ok [tree 8b3cd31eeb92] (2026-12-02T14:07:02Z)
- (audit maintainer) `fm audit run (findings deferred to T-10055)` → ok [tree 8b3cd31eeb92] (2026-12-02T14:07:02Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 131 tests in 23.4s (88 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 2s; cpu 50.0 s; waited 8 s of 23 s wall for a slot (34%), 53 s summed over jobs) / OK [ran] [tree df5bf49288f3] [world c30dcdb9a4] (2026-12-02T15:24:40Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 1s; cpu 2.6 s) / OK [ran] [tree df5bf49288f3] [world c30dcdb9a4] (2026-12-02T15:24:44Z)
- (step 3) `python3 plugin/tests/run.py test_smoke test_smoke_profiles test_audit_run` → exit 0 · Ran 26 tests in 14.9s (5 jobs, 14 at a time; slowest: Smoke 2s, SurfaceEvidence 1s, ProfilesInThePageScript 1s; cpu 14.9 s); 115 more green in the cache / OK [ran] [tree df5bf49288f3] [world c30dcdb9a4] (2026-12-02T15:25:00Z)
- (step 4) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 14 at a time; slowest: ; cpu 11.5 s); 6 more green in the cache / OK [ran] [tree df5bf49288f3] [world c30dcdb9a4] (2026-12-02T15:25:19Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 95 tests in 21.5s (80 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 44.2 s; waited 6 s of 21 s wall for a slot (29%), 41 s summed over jobs); 36 more green in the cache / OK [ran] [tree da33698b2e2b] [world c30dcdb9a4] (2026-12-02T15:44:48Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 5 tests in 4.4s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 3s; cpu 4.2 s) / OK [ran] [tree da33698b2e2b] [world c30dcdb9a4] (2026-12-02T15:44:54Z)
- (step 3) `python3 plugin/tests/run.py test_smoke test_smoke_profiles test_audit_run` → exit 0 · Ran 7 tests in 10.5s (3 jobs, 14 at a time; slowest: SurfaceEvidence 1s, ProfilesInABrowser 0s, SmokeInABrowser 0s; cpu 8.8 s); 134 more green in the cache / OK [ran] [tree da33698b2e2b] [world c30dcdb9a4] (2026-12-02T15:45:06Z)
- (step 4) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 14 at a time; slowest: ; cpu 12.9 s); 6 more green in the cache / OK [ran] [tree da33698b2e2b] [world c30dcdb9a4] (2026-12-02T15:45:23Z)
- (audit intent) `Read the brief and the recorded decisions for T-8322: judge runs read-only with no parent or builder ids and times out as unjudged; boxes go beside the screenshot for the design reviewer; only this tree's smoke shots; task-named shots get no boxes file. Two reviewer passes (rounds 1 and 2) across five lenses.` → Clean after round 2. MEDIUM (named shots without boxes) kept by decision: a builder's sibling file must not reach the reviewer. LOW: JUDGE_TIMEOUT is pre-existing from T-8028, noted here, not changed. [tree da33698b2e2b] (2026-12-02T15:45:47Z)
- (audit adversary) `Round 2 review of page text reaching the boxes file: selectors are structural tag[n] paths only, never id or class (test_page_text_never_reaches_the_boxes_file_as_a_selector). run_shots rejects a boxes file that is not a dict with dom and svg lists, including []. Judge trust path (fix-session decline text reaching the judge prompt; UPHELD accepts the lane) is pre-existing and filed to T-6353's follow-ups, not changed here.` → Round-2 MEDIUM (hyphenated sentence passed the id rule) and LOW (run_shots accepted []) fixed and covered by tests. Verified by tests after the later tag[n] selector change, not re-reviewed. Open: the judge trust path, pre-existing, filed. [tree da33698b2e2b] (2026-12-02T15:45:48Z)
- (audit edge) `Timing: round-1 LEAD (judge and extraction timing) measured and refuted: extraction 84-108 ms on a 5800-element page at dpr 2 after the tag[n] selector (was 380-480 ms with the nth-of-type arrays); box file 36 KB, capped at 200 per list. Round-2 MEDIUM: prompt now says document space, fixed boxes in the viewport, capped means unknown not absent. Round-2 LOW: capped true only past 200, boundary test added.` → Clean. Round-2 fixes are test-verified (DomSvgBoxExtraction 5/5, test_audit_run and smoke 130/130), not re-reviewed. [tree da33698b2e2b] (2026-12-02T15:45:50Z)
- (audit operator) `Round-2 MEDIUM: a design pass could carry about 240 KB of boxes. The prompt now states the size and tells the reviewer to read only the files the picture needs. A box file is now ~36 KB (measured). Per-pass token cost is tracked under T-10064 and gated there.` → Open cost, tracked under T-10064 (FEATURE M, captured): the extraction cost gate and the per-pass token gate are not done in T-8322. [tree da33698b2e2b] (2026-12-02T15:45:51Z)
- (audit maintainer) `Round-1 MEDIUM: skip hid a missing browser; the AC3 test now fails without node and Playwright (decision 5). Round-1 LOW: 'if upheld' with None; the comment is clarified, behaviour unchanged (None takes the same not-accepted path as a rejection). CHANGELOG line 13 kept as a routine entry. The selector change touched only smoke_web.cjs and its tests.` → Clean. The fail-not-skip rule means machines without node see this test fail; a decision recorded for T-8322. [tree da33698b2e2b] (2026-12-02T15:45:52Z)
- (audit edge) `Gates: evidence recorded for all four steps (trigger suite 131/131; DomSvgBoxExtraction 5/5; smoke, smoke_profiles, audit_run 130/130; BaseTree/TaskBase OK). Five audit lenses recorded after the last change from the round-1 and round-2 reviewer passes. Round-2 fixes are test-verified, not re-reviewed. Selector changed to tag[n] after review (faster: 84-108 ms, 36 KB); DOM/SVG tests pass on it.` → extraction 84-108 ms at 5800 elements; box file 36 KB capped at 200 per list [tree da33698b2e2b] (2026-12-02T15:46:15Z)
- (audit adversary) `Gates: evidence recorded for all four steps (trigger suite 131/131; DomSvgBoxExtraction 5/5; smoke, smoke_profiles, audit_run 130/130; BaseTree/TaskBase OK). Five audit lenses recorded after the last change from the round-1 and round-2 reviewer passes. Round-2 fixes are test-verified, not re-reviewed. Selector changed to tag[n] after review (faster: 84-108 ms, 36 KB); DOM/SVG tests pass on it.` → page text never reaches the boxes file as a selector; test-verified [tree da33698b2e2b] (2026-12-02T15:46:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 1.1 s) / OK [ran] [tree da33698b2e2bf2306a7ca3089ba6c96ee394a931] [world c30dcdb9a4] (2026-12-02T15:47:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 1s; cpu 1.1 s) / OK [ran] [tree da33698b2e2bf2306a7ca3089ba6c96ee394a931] [world c30dcdb9a4] (2026-12-02T15:47:13Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 5 tests in 3.1s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 2s; cpu 3.7 s) / OK [ran] [tree da33698b2e2bf2306a7ca3089ba6c96ee394a931] [world c30dcdb9a4] (2026-12-02T15:47:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree da33698b2e2b] (2026-12-02T15:53:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree da33698b2e2b] (2026-12-02T15:53:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree da33698b2e2b] (2026-12-02T15:53:44Z)
- (audit adversary) `fm audit run (findings deferred to T-10073)` → ok [tree da33698b2e2b] (2026-12-02T15:53:45Z)
- (audit edge) `fm audit run (findings deferred to T-10073)` → ok [tree da33698b2e2b] (2026-12-02T15:53:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree da33698b2e2b] (2026-12-02T15:55:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree da33698b2e2b] (2026-12-02T15:55:31Z)
- (audit adversary) `fm audit run (findings deferred to T-10073)` → ok [tree da33698b2e2b] (2026-12-02T15:55:32Z)
- (audit edge) `fm audit run (findings deferred to T-10073)` → ok [tree da33698b2e2b] (2026-12-02T15:55:32Z)
- (audit maintainer) `fm audit run (findings deferred to T-10073)` → ok [tree da33698b2e2b] (2026-12-02T15:55:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 1.4 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:29:43Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 5 tests in 9.8s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 4s; cpu 4.3 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:29:54Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 5 tests in 5.4s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 3s; cpu 4.4 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:30:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 1.4 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:30:09Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 1s; cpu 1.5 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:30:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 5 tests in 5.5s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 4s; cpu 4.3 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:30:21Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger && python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 30.8s (2 jobs, 14 at a time; slowest: BaseTree 3s, TaskBase 1s; cpu 20.6 s) / OK [ran] [tree 4e98633737ce] [world c30dcdb9a4] (2026-12-02T16:31:29Z)
- (audit intent) `sampo:fm-reviewer ae63b12f6ad85239c` → approve with nits, 0 findings [tree 4e98633737ce] (2026-12-02T16:35:13Z)
- (audit adversary) `sampo:fm-reviewer ae63b12f6ad85239c` → approve with nits, 1 finding [tree 4e98633737ce] (2026-12-02T16:35:13Z)
- (audit edge) `sampo:fm-reviewer ae63b12f6ad85239c` → approve with nits, 0 findings [tree 4e98633737ce] (2026-12-02T16:35:13Z)
- (audit operator) `sampo:fm-reviewer ae63b12f6ad85239c` → approve with nits, 1 finding [tree 4e98633737ce] (2026-12-02T16:35:13Z)
- (audit maintainer) `sampo:fm-reviewer ae63b12f6ad85239c` → approve with nits, 0 findings [tree 4e98633737ce] (2026-12-02T16:35:13Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction && python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 11.8s (0 jobs, 14 at a time; slowest: ; cpu 7.6 s); 104 more green in the cache / OK [ran] [tree a8dffaf64ad2] [world c30dcdb9a4] (2026-12-02T16:39:10Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 6 tests in 7.2s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 5s; cpu 5.0 s) / OK [ran] [tree a8dffaf64ad2] [world c30dcdb9a4] (2026-12-02T16:39:19Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k DomSvgBoxExtraction` → exit 0 · Ran 6 tests in 7.6s (1 jobs, 14 at a time; slowest: DomSvgBoxExtraction 5s; cpu 4.9 s) / OK [ran] [tree a8dffaf64ad2] [world c30dcdb9a4] (2026-12-02T16:39:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k JudgeReadOnlyEnv` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 14 at a time; slowest: JudgeReadOnlyEnv 0s; cpu 1.4 s; waited 7 s of 9 s wall for a slot (73%), 7 s summed over jobs) / OK [ran] [tree a8dffaf64ad2] [world c30dcdb9a4] (2026-12-02T16:39:39Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k JudgeShortTimeout` → exit 0 · Ran 2 tests in 11.2s (1 jobs, 14 at a time; slowest: JudgeShortTimeout 2s; cpu 1.5 s; waited 8 s of 11 s wall for a slot (69%), 8 s summed over jobs) / OK [ran] [tree a8dffaf64ad2] [world c30dcdb9a4] (2026-12-02T16:39:52Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger && python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 30.2s (2 jobs, 14 at a time; slowest: BaseTree 3s, TaskBase 1s; cpu 21.1 s) / OK [ran] [tree a8dffaf64ad2] [world c30dcdb9a4] (2026-12-02T16:41:00Z)
- (audit intent) `sampo:fm-reviewer pass on the review brief` → approve; AC3 verify now also runs test_audit_run (design-lens wiring) [tree a8dffaf64ad2] (2026-12-02T16:41:16Z)
- (audit adversary) `sampo:fm-reviewer pass on the review brief` → page-chosen tag name fixed: allow-list, else el; test_a_page_chosen_tag_name_never_reaches_the_selector red then green [tree a8dffaf64ad2] (2026-12-02T16:41:17Z)
- (audit edge) `sampo:fm-reviewer pass on the review brief` → no HIGH; missing node/Playwright fails loudly by design (logged decision), kept [tree a8dffaf64ad2] (2026-12-02T16:41:18Z)
- (audit operator) `sampo:fm-reviewer pass on the review brief` → timed-out judge spend unledgered: captured as a follow-up [tree a8dffaf64ad2] (2026-12-02T16:41:19Z)
- (audit maintainer) `sampo:fm-reviewer pass on the review brief` → duplicated env pop list: captured as a follow-up [tree a8dffaf64ad2] (2026-12-02T16:41:20Z)
- (audit intent) `sampo:fm-reviewer pass on the review brief (5 lenses); findings verified; adversary fix red-then-green; edge kept as a logged decision` → approve; AC3 verify now also runs test_audit_run [tree a8dffaf64ad2] (2026-12-02T16:42:14Z)
- (audit adversary) `sampo:fm-reviewer pass on the review brief (5 lenses); findings verified; adversary fix red-then-green; edge kept as a logged decision` → page-chosen tag names allow-listed, else el; red then green [tree a8dffaf64ad2] (2026-12-02T16:42:14Z)
- (audit edge) `sampo:fm-reviewer pass on the review brief (5 lenses); findings verified; adversary fix red-then-green; edge kept as a logged decision` → no HIGH; missing node/Playwright fails loudly by design, kept [tree a8dffaf64ad2] (2026-12-02T16:42:14Z)
- (audit operator) `sampo:fm-reviewer pass on the review brief (5 lenses); findings verified; adversary fix red-then-green; edge kept as a logged decision` → timed-out judge spend unledgered, captured as T-10099 [tree a8dffaf64ad2] (2026-12-02T16:42:14Z)
- (audit maintainer) `sampo:fm-reviewer pass on the review brief (5 lenses); findings verified; adversary fix red-then-green; edge kept as a logged decision` → duplicated env pop list, appended to T-6136's follow-ups [tree a8dffaf64ad2] (2026-12-02T16:42:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a8dffaf64ad2] (2026-12-02T18:53:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a8dffaf64ad2] (2026-12-02T18:53:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a8dffaf64ad2] (2026-12-02T18:53:52Z)
- (audit intent) `fm audit run (findings deferred to T-10172)` → ok [tree a8dffaf64ad2] (2026-12-02T18:53:54Z)
- (audit maintainer) `fm audit run (findings deferred to T-10172)` → ok [tree a8dffaf64ad2] (2026-12-02T18:53:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a62844ebe1)` → as recorded before the merge, after lane tip a62844ebe1 [tree 63e26186246d] (2026-12-02T19:26:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a62844ebe1)` → as recorded before the merge, after lane tip a62844ebe1 [tree 63e26186246d] (2026-12-02T19:26:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a62844ebe1)` → as recorded before the merge, after lane tip a62844ebe1 [tree 63e26186246d] (2026-12-02T19:26:09Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a62844ebe1)` → as recorded before the merge, after lane tip a62844ebe1 [tree 63e26186246d] (2026-12-02T19:26:09Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a62844ebe1)` → as recorded before the merge, after lane tip a62844ebe1 [tree 63e26186246d] (2026-12-02T19:26:09Z)
## Log
- 2026-11-29T23:25:56Z created
- 2026-11-30T08:35:05Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-30T10:36:38Z planning pass: wrote dissent from one model call
- 2026-11-30T10:36:59Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanes.py
- 2026-12-02T13:23:38Z lane: ~/.claude/foreman.lanes/T-8322 on foreman/T-8322
- 2026-12-02T13:23:43Z focused
- 2026-12-02T13:23:43Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-12-02T13:23:59Z focused
- 2026-12-02T13:34:12Z scope: widened to plugin/lib/smoke_web.cjs (brief step 3 names it; extractBoxes + .boxes.json in check())
- 2026-12-02T13:45:24Z scope: plugin/lib/sampo/cli.py design prompt gets each screenshot's boxes file (T-8116 AC3: the reviewer reads them beside the PNG)
- 2026-12-02T13:45:25Z scope: plugin/tests/test_audit_run.py covers the design prompt's boxes line (T-8116 AC3)
- 2026-12-02T13:54:37Z done
- 2026-12-02T13:55:04Z committed e23e4ee988 (7 files)
- 2026-12-02T13:55:41Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T14:23:21Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-12-02T15:03:17Z scope: plugin/lib/sampo/smoke.py run_shots (the design prompt's smoke shots, this tree only; T-8322 review round 2)
- 2026-12-02T15:04:06Z scope: CHANGELOG.md (the Unreleased line; the review found it said the design-reviewer wiring is not done, which the diff does)
- 2026-12-02T15:08:31Z scope: plugin/tests/test_audit_run.py — the named-screenshot boxes tests now pin this tree's smoke runs only (T-8322 review); they need the cli.py cmd_audit change, which is leased by T-8295
- 2026-12-02T15:21:20Z scope: plugin/lib/sampo/cli.py cmd_audit design block — the screenshots the design reviewer gets are this tree's smoke runs with their boxes (smoke.run_shots); the lease holder T-8295 released its lease
- 2026-12-02T15:22:43Z lane pilot: its worktree changed during review (uncommitted edits at b773e0cf7fbd); changed: 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit_run.py'; nothing accepted, rerun the pilot
- 2026-12-02T15:29:58Z scope: plugin/lib/smoke_web.cjs — the selector sanitiser (ids and classes must be plain identifiers; the design reviewer reads boxes.json as a file, T-8322 review: adversary)
- 2026-12-02T15:46:08Z scope: the design-block boxes wiring (cli.py cmd_audit, smoke.py run_shots), the boxes extractor (smoke_web.cjs, incl. the tag[n] selector after review), the tests of those paths (test_audit_run.py, test_lanes.py DomSvgBoxExtraction), and CHANGELOG.md line 13; all were needed for the AC3 boxes and the close
- 2026-12-02T15:46:33Z done
- 2026-12-02T15:46:40Z committed e484edbc09 (8 files)
- 2026-12-02T15:47:03Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T16:23:59Z land: parked: conflicts with foreman/build: plugin/tests/test_lanepilot_trigger.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T16:29:28Z scope: merged foreman/build (58 trunk commits) into the lane to resolve merge_conflict in plugin/tests/test_lanepilot_trigger.py; the other files listed are trunk's own changes from that merge, not this task's edits
- 2026-12-02T16:38:49Z scope: plugin/lib/smoke_web.cjs is the DOM-box extractor from step 3 (T-8116); the tag allow-list fix from the review touches it
- 2026-12-02T16:42:48Z done
- 2026-12-02T17:17:05Z blocked: the lane pilot gave up resolving its park; open findings: LOW plugin/lib/smoke_web.cjs:64 (adversary): 68 / LOW plugin/lib/sampo/lanepilot.py:2079 (operator): 2084 / (tripwire): T-6861 and T-6862 are marked met with no test run; the report says 'Not run' and gives no command output. / (tripwire): T-8116 is marked partly verifiable, but the report never checks that devicePixelRatio is normalised or (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T19:25:38Z merged foreman/T-8322 in merge train
- 2026-12-02T19:25:57Z scope: widened by the lane diff reviewed and merged at tip a62844ebe1 (land)
- 2026-12-02T19:26:20Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T19:26:29Z done
- 2026-12-02T19:26:29Z land: close commit pending
- 2026-12-02T19:26:57Z land: close committed
- 2026-12-02T19:26:58Z lane removed: ~/.claude/foreman.lanes/T-8322
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- T-6861 and T-6862 are one change to `lanepilot.judge_declines`: its environment moves off `_fix_env` onto the reviewer's read-only set, and its timeout moves off `FIX_TIMEOUT`. T-8116 is a separate UI-gate feature.
- T-6861 is only an env swap: `judge_declines` stops building from `_fix_env` and drops `HEADLESS`, `PILOT_LANE`, and `FOREMAN_DRIVE_TASK`. T-6862 is a separate constant change.
- T-8116 is only box extraction: DOM and SVG boxes feed `check_layout` for builder-supplied layouts. The design-lens reviewer's screenshot pass stays as it is.
- The judge timeout is a new named setting rather than a literal, so it can be tuned without touching the builder's `FIX_TIMEOUT`.
Approaches:
- Add a reviewer-env constructor beside `_fix_env` that starts from an allowlist of read-only variables, not from the builder's env with keys removed. Pass it into `judge_declines` only.
- Add a `JUDGE_TIMEOUT` constant next to `FIX_TIMEOUT` and apply it at the judge's subprocess call. Leave `FIX_TIMEOUT` untouched so the builder keeps its 20 minutes.
- For T-8116, run a script in the headless browser that walks the DOM and SVG nodes and emits `{selector, x, y, w, h}` records. Feed those records into `check_layout` the same way a builder's boxes arrive.
- Give the design-lens reviewer the same extracted boxes next to the screenshot path, so it can cite coordinates. Keep screenshot-only review as the fallback when extraction fails.
Failure modes:
- An allowlist built by copying `_fix_env` and deleting keys misses variables set by a parent process or a caller. The judge still inherits builder state. Check by dumping the env from inside the judge subprocess.
- The short timeout kills the judge mid-verdict, and the kill is reported as a declined-finding failure rather than a timeout. Or the new timeout is applied to the wrapper and not the subprocess, so the 20-minute limit still governs in practice.
- DOM/SVG extraction misses transformed, clipped, or shadow-DOM elements, and nested SVG transforms. Boxes then land in the wrong coordinate space relative to screenshot pixels, which means scroll offset and devicePixelRatio were not normalised.
- Boxes and screenshot are captured at different viewport states, for example before fonts load or before scroll resets. The design-lens reviewer then cites regions that do not match the image.
## Dissent
- [x] rival reading: **Two small fixes, one ticket in scope.** T-6861 and T-6862 both change `lanepilot.judge_declines` (probably in `plugin/lib/sampo/lanepilot.py`). The judge should stop calling `_fix_env()` and use the same read-only env builder the reviewer pass uses (e.g. `_review_env`/`_reviewer_env`). It should … — answered: adopted: the two judge fixes (T-6861, T-6862) go into judge_declines as one change; the narrower cut that drops T-8116 is rejected, because its criterion is already in this batch.
- [x] rival reading: **Shared judge/reviewer config.** Instead of patching the call site, give the judge its own subprocess profile, `(env, timeout)` as a named role next to fix and review. The builder env (`HEADLESS`, `PILOT_LANE`, `FOREMAN_DRIVE_TASK`) then can't leak into non-builder roles again. — answered: rejected: a named judge profile is more churn than two fixes need here; the judge gets the reviewer's read-only env directly, and the test in the sixth answer guards against regression.
- [x] rival reading: **Strip three variables (narrowest reading).** Remove only `HEADLESS`, `PILOT_LANE` and `FOREMAN_DRIVE_TASK` from the judge env, and leave the base the same. — answered: rejected: stripping three names from the builder env is a blocklist that misses future builder variables; the read-only env is the safer base.
- [x] rival approach: **Minimal call-site swap.** In `judge_declines`, replace `_fix_env(...)` with the reviewer's env function and replace `timeout=FIX_TIMEOUT` with a new module constant `JUDGE_TIMEOUT` (a few minutes). Handle `subprocess.TimeoutExpired` the way the reviewer path does, by treating the decline as unjud… — answered: adopted: this is the plan: pass the reviewer env into judge_declines and add a JUDGE_TIMEOUT constant, with TimeoutExpired handled the way the reviewer path does.
- [x] rival approach: **Role table.** Introduce `_ROLE_ENV = {"fix": _fix_env, "review": _review_env, "judge": _review_env}` and `_ROLE_TIMEOUT`, and route `judge_declines`, the fix call and the review call through one `_run_role(role, ...)`. This is more churn, but it makes both regressions structurally impossible. — answered: rejected: a role table with _run_role reroutes the fix and review calls too, which is a larger refactor than this batch needs.
- [x] rival approach: **Tests that pin both regressions.** Monkeypatch `subprocess.run`/`Popen` inside `lanepilot` and assert on the judge's call. The `env` must lack `PILOT_LANE`, `FOREMAN_DRIVE_TASK` and `HEADLESS`, and must carry the reviewer's read-only marker. The `timeout` must be well under `FIX_TIMEOUT`. Put the… — answered: adopted: the failing tests monkeypatch subprocess in lanepilot and assert that the judge env lacks the three builder variables, carries the read-only marker, and has a timeout under FIX_TIMEOUT.
- [x] rival approach: **T-8116, if in scope.** Add a box-extraction script for the headless browser that calls `getBoundingClientRect` on DOM nodes and `getBBox` on SVG nodes, then pass its output into `check_layout`. Add a design-lens reviewer step that consumes the screenshots, and wire it in behind the T-3755 UI gate. — answered: adopted: the box extraction (getBoundingClientRect on DOM nodes, getBBox on SVG nodes) feeds check_layout, which is what T-8116 needs; the design-lens screenshot pass is left out here, since its crit…
- [x] rival reading: T-6861 is only an env swap: `judge_declines` stops building from `_fix_env` and drops `HEADLESS`, `PILOT_LANE`, and `FOREMAN_DRIVE_TASK`. T-6862 is a separate constant change. — answered: adopted: in part, T-6861 and T-6862 get their own tests (plan step 1); rejected: stripping three names from the builder env, since the judge already runs with the read-only child env (ideas.child_env…
- [x] rival reading: The judge timeout is a new named setting rather than a literal, so it can be tuned without touching the builder's `FIX_TIMEOUT`. — answered: adopted: the judge timeout is the named setting JUDGE_TIMEOUT (lanepilot.py:820, 5 min); FIX_TIMEOUT (813, 20 min) stays untouched for the builder
- [x] rival approach: Add a `JUDGE_TIMEOUT` constant next to `FIX_TIMEOUT` and apply it at the judge's subprocess call. Leave `FIX_TIMEOUT` untouched so the builder keeps its 20 minutes. — answered: adopted: the timeout applies at the judge's own child call (lanepilot.py:1913), and a timed-out judge is reported as unjudged, not as a rejected finding (criterion 2)
- [x] rival approach: For T-8116, run a script in the headless browser that walks the DOM and SVG nodes and emits `{selector, x, y, w, h}` records. Feed those records into `check_layout` the same way a builder's boxes arrive. — answered: adopted: in part, DOM and SVG boxes extend plugin/lib/smoke_web.cjs (getBoundingClientRect at 354-386) with getBBox for SVG; check_layout is not in plugin/lib (only a fixture name in test_lanes.py:95…
- [x] rival approach: Give the design-lens reviewer the same extracted boxes next to the screenshot path, so it can cite coordinates. Keep screenshot-only review as the fallback when extraction fails. — answered: adopted: the design-lens reviewer gets the boxes beside the screenshot, with screenshot-only review as the fallback when extraction fails (plan step 3, criterion 3)
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-6658 [FEATURE M, blocked, 3 steps] Batch: A child task's close checks off the par…; The land closes a merged task without a…; Headless lane runs: the lane… — lesson: A…
- T-8288 [FIX M, done, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba… — lesson: a fail-c…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Lessons
- A producer whose only test writes the consumer's input by hand passes while nothing reads the real output: test the producer into the consumer
- Measure the extractor after a selector change: the per-sibling array form was about 5x slower than a counting loop (380-480 ms vs 84-108 ms).
- A merge conflict at file end from two appended test classes: keep both sides when names differ; check the trunk side for the same class name first
- none: not stated by the builder
## Plan gaps
- failed first: step 2 T-8116 (red first): in plugin/tests/test_lanes.py add DomSvgBoxExtraction with a fixed viewport, a …
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/smoke.py
- plugin/lib/smoke_web.cjs
- plugin/tests/test_audit_run.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/tests/test_lanes.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
