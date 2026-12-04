---
id: T-5092
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_first_failures.py]
depends_on: [T-5046, T-5047, T-5090]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-12-02T01:43:38Z
parent: T-4309
big_key: c1
big_sig: 750d55a5
harness_plan: big
batched_in: T-6773
---
# One reader for a run first failures
## Raw request
> Child c1 of T-4309 (Tests cost what changed): One reader for a run first failures
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (done): T-3306 hub files select by changed symbol (cli._hub_tests, map.changed_symbols); T-3603 the run-cache source of the affected set (map.ran_tests); T-3468 and T-3666 the ship takes the gates pass and the verify uncached full pass on its tree (release._gated_pass, release._verified, lanes.pm_full_pass); T-4268 and T-4286 sampo check and lane accept name failures from the record (cli._cmd_check run_ids, train lane check near train.py 3461).
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
## Assumptions (confidence)
## Acceptance criteria
- [ ] core.first_failures reads failing tests and first exception lines from the record stamped with the run id, falls back to the output FAIL and ERROR blocks, and the ship refusal and the train probe notes read through it — verify with `python3 plugin/tests/run.py test_first_failures`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] once T-5046 and T-5047 have landed, add core.first_failures(root, cmd, run_id, output) beside core.run_record from release._red_tests and train._first_failures, and make both call it  <- CURRENT
2. [ ] test a record, a cut output with no record, a subTest failing twice under one test, and a record that cannot be read
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:02Z set depends_on=['T-5046', 'T-5047', 'T-5090']
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
- [ ] CLEAN: LOW findings left open on merged tasks, re-checked on trunk 2026-11-21: all_touches drops symlinked edit paths so a UI edit through a link is never smoke-gated (core.py:8729, T-5026); Infinity and 1e308 pass the > 0 check (test_native_deci… (f-0760297e followup) — whole text: audits/T-5092.finding-0760297e.md
- [ ] FIX: builder_brief: when a step or verify names a REPO_SHAPE module (core.py:7162) or asks for a real _shape_run, annotate it 'the lane accept runs this; never run it in the lane' (T-5511): T-5590, T-5598 and T-5600 builders each hit the confli… (f-7eb36b7c followup) — whole text: audits/T-5092.finding-7eb36b7c.md
- [ ] FIX: edge items from T-5378's review: consent_note on a fresh install (no state folder yet) says overrides are set (core.py:447); set_panic under an override records the pause owner as user (core.py:1918) (f-e78135f1 discovered)
- [ ] FIX: _STRING_LITERAL and _REGEX_EXEC (core.py) backtrack exponentially on an unclosed quote or slash followed by many backslashes: a crafted diff line hangs process_tier, the close and the lane diff gate. Pre-existing in HEAD. Fix: a backslash … (f-42d6b64e discovered) — whole text: audits/T-5092.finding-42d6b64e.md
- [ ] FEATURE: O_NOFOLLOW on the sibling lock opens T-5733 left: concerns.py, ahead.py, steermeter.py, moonscale.py, louhi.py, worksgrow.py, core.py gate/failure locks (~11414, ~11451); and sampo lane merge's c.lock(land, timeout=1) can still wait on a l… (f-ab365766 discovered) — whole text: audits/T-5092.finding-ab365766.md
- [ ] FEATURE: - Pre-existing: a same-tip both-unreadable pass records an ok audit with tree "" (lanepilot.py:2446; core.py:5761, 5800), so an edit hidden by a persistently unreadable id goes unseen (f-a70c8fad discovered)
- [ ] FEATURE: - core.py:9379: finished_lanes reviews every non-dropped task with a lane, wider than the diff's own account of which statuses the pilot reviews (f-7130ef2e discovered)
- [ ] FEATURE: - core.py:2732: `same_process` falls back to pid-only `_alive` when a marker has no ticks (f-c3d0a3c0 discovered)
- [ ] FEATURE: core.py` and `eco.py` serve steps but no plan step names them (intent, LOW). Also `_pm_red_fix` builds rows from `turn[k]` with no type check on `classes (f-20a114fc discovered)
- [ ] FEATURE: steps() sets current on done steps too, so current_step() can return a done step (core.py steps(), pre-existing; T-8416 kept it out of scope) (f-b98f6a1f discovered)
