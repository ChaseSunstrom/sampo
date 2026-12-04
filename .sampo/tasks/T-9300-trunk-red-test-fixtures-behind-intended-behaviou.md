---
id: T-9300
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/tests/test_audit_prep.py, plugin/tests/test_drive_wait.py, plugin/tests/test_hooks.py, plugin/tests/test_foresight_dates.py, plugin/tests/test_builder.py, plugin/tests/test_cardauthor.py, plugin/tests/test_export.py, plugin/tests/test_backtest.py, plugin/tests/test_profile.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/models.py]
depends_on: []
source: discovered
created: 2026-12-01T07:26:07Z
updated: 2026-12-03T06:09:13Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_audit_prep, python3 plugin/tests/run.py test_drive_wait, python3 plugin/tests/run.py test_foresight_dates]
rival_at: 2026-12-02T07:58:58Z
builder_model: haiku
lane_branch: worktree-agent-a3fd48cfc162e7da0
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T09:17:02Z
plan0_scope: [plugin/tests/test_audit_prep.py, plugin/tests/test_drive_wait.py, plugin/tests/test_hooks.py, plugin/tests/test_foresight_dates.py, plugin/tests/test_builder.py, plugin/tests/test_cardauthor.py, plugin/tests/test_export.py, plugin/tests/test_backtest.py, plugin/tests/test_profile.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/models.py]
verify_gaps: []
pilot_for: 2026-12-02T09:56:08Z
review_tree: 1e002244e5b8
pilot_tip: 191e405ca054e2ed14d75bec26918b6c5bbb0b0b
pilot_inputs: 2298e5c35261c81be6ef3c965398dd83f4bc88e7e3bedff0efa4140124220246
pilot_code: 513569450f61
pilot_ok: [adversary:191e405ca054e2ed14d75bec26918b6c5bbb0b0b, operator:191e405ca054e2ed14d75bec26918b6c5bbb0b0b]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T10:09:17Z
changes_asked_tree: 1e002244e5b8
pilot_relayed: 2026-12-02T10:17:17Z
pilot_outcome: exception
pilot_reason: changes needed: intent, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-12-02T09:56:08Z
pilot_done_tip: 42955e554c852a249c04caa733ccdd9e15889d45
pilot_done_at: 2026-12-02T10:17:20Z
pilot_exc_tip: 42955e554c852a249c04caa733ccdd9e15889d45
pilot_exc_tries: 1
pilot_exc_code: 513569450f61
pilot_exc_at: 2026-12-02T10:17:20Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a3fd48cfc162e7da0
resume_model: sonnet
builder: 2026-12-03T06:09:13Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Trunk red: test fixtures behind intended behaviour changes (audit_prep, drive_wait, foresight_dates, builder.Contract, cardauthor.Grow, export.CallingCards, backtest, profile.Profile, hooks.Approvals)
## Raw request
> Trunk red: test fixtures behind intended behaviour changes (audit_prep, drive_wait, foresight_dates, builder.Contract, cardauthor.Grow, export.CallingCards, backtest, profile.Profile, hooks.Approvals)
## Interpretation
Reading 1 (chosen): the stale expectations are tests, each left behind by a commit that changed behaviour on purpose. Checked on trunk now: AuditPrepTrunkBase (test_audit_prep.py:64) and Approvals (test_hooks.py:2234) are green, so they need no plan, and the hooks.py:3726 change in the task is dropped. Seven classes are red: Contract (test_builder.py:307; 2 tests), DriveWait (test_drive_wait.py:10; 1), Grow (test_cardauthor.py:270; 1), RetiringRowsFlipOnTheirDay (test_foresight_dates.py:15; 1), Backtest (test_backtest.py:9; 7), CallingCards (test_export.py:98; 1), Profile (test_profile.py:33; 2). Reading 2 (ruled out): change the source to match the old fixtures. Ruled out for the classes whose commit's title states the change on purpose: the routines line (commit 2e40b40a46, T-5819) and the Cards line (4b0211861e, T-6813) are intended, and reverting them breaks those commits.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Contract: the builder's confine refusal is asserted by its current wording and the lane rm exit code is pinned with its stderr — verify with `python3 plugin/tests/run.py test_builder -k Contract`
- [ ] DriveWait: the backdate helper is available to the drive-wait tests through HookCase — verify with `python3 plugin/tests/run.py test_drive_wait -k DriveWait`
- [ ] RetiringRowsFlipOnTheirDay: the pinned row is one still in _RETIRING_ROWS and the flip is checked on it — verify with `python3 plugin/tests/run.py test_foresight_dates -k RetiringRowsFlipOnTheirDay`
- [ ] Grow: the cardauthor test names a card whose coverage meets COVER_FLOOR, or asserts the real pending list — verify with `python3 plugin/tests/run.py test_cardauthor -k Grow`
- [ ] CallingCards: the export test calls a card the fixture creates in the cards folder it sets — verify with `python3 plugin/tests/run.py test_export -k CallingCards`
- [ ] Backtest: the calling card the test writes lies outside the repo root the test builds, so card_dirs keeps it — verify with `python3 plugin/tests/run.py test_backtest -k Backtest`
- [ ] Profile: a fresh install's subagent context equals the routines line plus the Cards line the hook builds, with no profile text — verify with `python3 plugin/tests/run.py test_profile -k Profile`
- [ ] AuditPrepTrunkBase and Approvals stay green — verify with `python3 plugin/tests/run.py test_audit_prep -k AuditPrepTrunkBase`
## Non-goals
## Approach (options → choice → why)
1. use-what-exists: update each stale assertion to the behaviour its named commit made, reusing the helpers the tests already import (HookCase, test_hooks.py:367; the fixture builders in each file). Likely outcome: the seven classes pass with test edits only. Fails if: a commit's change was not meant to stand; then that class moves to option 2 for its own site. 2. restore old behaviour in code: revert the commit's change in its source file. Likely outcome: the seven pass with no test edit. Fails if: a later task depends on the changed behaviour, as T-5819 does for the routines line. 3. do-less: skip the seven classes with a reason. Likely outcome: still red, since a skip is not green (plugin/tests/run.py:2167 requires no skipped), and it hides regressions. Rejected. Choice 1 (75%): each red names a commit whose title states the change on purpose, so the stale side is most often the test.
## Risks and rollback
A test edit that loosens an assertion hides a regression: each edit keeps the assertion's intent (for example assertEqual becomes an exact match on the new text, not an assertIn on a fragment); the hooks.py change must keep the T-9039 build hint and its pasted-log routing; backtest's fixture move must keep the card outside the repo root the way the card_dirs rule expects; cardauthor's coverage needs the count-words card's coverage score read before choosing between a test edit and a card fix (COVER_FLOOR 87, cardauthor.py:152-163); no edit may touch state/ or print the private-term list.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py; past FIXes T-6441, T-6668, T-6677, T-6689, T-6705.
## Execution prompt
## Steps
1. [ ] Red first: run each of the seven red classes alone on the start tree; they fail now (run output: Contract 2 tests, DriveWait 1, Grow 1, RetiringRowsFlipOnTheirDay 1, Backtest 7, CallingCards 1, Profile 2). For each class run git log -S on the symbol it fails on, and record the commit and the test-or-code verdict in a comment on that class.  <- CURRENT
2. [ ] Foresight and drive: in test_foresight_dates.py (lines 15-37) pin a row still listed in _RETIRING_ROWS (models.py:174 onward, a date after RETIRED_AS_OF); sonnet-4-5 moved to _RETIRED_ROWS (models.py:124). In test_drive_wait.py (lines 7 and 64) move backdate from test_hooks.py:539 into HookCase so DriveWait finds it. In test_builder.py at lines 337 and 500-510 assert the current guard wording and pin the lane rm exit code with its stderr.
3. [x] Cards and profile: in test_cardauthor.py (lines 358-360) name the card whose coverage the pending list reads, and assert its real pending list. In test_export.py (lines 98-129) call the card the fixture creates. In test_backtest.py (lines 9-76) place the cards folder outside self.tmp's repo root so card_dirs keeps it. In test_profile.py (lines 93 and 153) assert the context equals the routines line plus the Cards line that the hook builds (commits 2e40b40a46 and 4b0211861e), and no profile text.
4. [x] Run each of the seven classes alone and AuditPrepTrunkBase; then sampo check --affected on the touched test files. If a commit's stated intent does not match the test, switch that class to option 2 and say why in the commit.
## Resume here
<!-- auto -->
- 2026-12-02T11:02:32Z step 3/4: Cards and profile: in test_cardauthor.py (lines 358-360) name the card whose coverage the pending list reads, and assert its real pending list. In test_export.py (lines 98-129) call the card the fixture creates. In test_backtest.py (lines 9-76) place the cards folder outside self.tmp's repo root so card_dirs keeps it. In test_profile.py (lines 93 and 153) assert the context equals the routines line plus the Cards line that the hook builds (commits 2e40b40a46 and 4b0211861e), and no profile text.
- git: worktree-agent-a3fd48cfc162e7da0; 7 uncommitted: plugin/tests/test_backtest.py, plugin/tests/test_builder.py, plugin/tests/test_cardauthor.py, plugin/tests/test_drive_wait.py, plugin/tests/test_export.py, plugin/tests/test_foresight_dates.py, plugin/tests/test_profile.py
- touched since last checkpoint: plugin/tests/test_profile.py, plugin/tests/test_builder.py, plugin/tests/test_backtest.py, plugin/tests/test_export.py, plugin/tests/test_cardauthor.py, plugin/tests/test_drive_wait.py, plugin/tests/test_foresight_dates.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → ✗ exit 1 · Ran 18 tests in 276.4s (15 jobs, 14 at a time; slowest: Contract.test_the_main_thread_in_a_subagent_builder_s_worktree_is_not_that_builder 8s, Contract.test_lane_merge_over_unrelated_uncommitted_work 7s, Contract.test_lane_merge_and_cache_only_removal 3s; cpu 22.2 s; waited 262 s of 276 s wall for a slot (95%), 1462 s summed over jobs; left free slots to others: a priority run 5 s of 276 s wall) / FAILED (2 classes: test_builder.Contract.test_a_builder_writes_only_in_its_worktree, test_builder.Contract.test_lane_rm_ignores_tool_caches) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_wait -k DriveWait` → ✗ exit 1 · Ran 12 tests in 39.1s (5 jobs, 14 at a time; slowest: DriveWaitQueue 13s, DriveWait.test_the_same_drive_block_twice_is_said_once 4s, DriveWait.test_a_drained_queue_is_held_by_a_fresh_job_and_not_by_an_old_service_with_no_record 3s; cpu 7.7 s; waited 16 s of 39 s wall for a slot (41%), 36 s summed over jobs) / FAILED (1 classes: test_drive_wait.DriveWait.test_a_drained_queue_is_held_by_a_fresh_job_and_not_by_an_old_service_with_no_record) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (ac 3) `python3 plugin/tests/run.py test_foresight_dates -k RetiringRowsFlipOnTheirDay` → ✗ exit 1 · Ran 5 tests in 4.6s (1 jobs, 14 at a time; slowest: RetiringRowsFlipOnTheirDay 0s; cpu 1.4 s) / FAILED (1 classes: test_foresight_dates.RetiringRowsFlipOnTheirDay) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (ac 4) `python3 plugin/tests/run.py test_cardauthor -k Grow` → ✗ exit 1 · Ran 10 tests in 19.2s (10 jobs, 14 at a time; slowest: Grow.test_grow_authors_pending_requests_most_repeated_first_in_batches 2s, Grow.test_grow_authors_as_many_at_once_as_it_has_workers 2s, Grow.test_grow_tops_up_a_short_queue_with_proposals 1s; cpu 5.3 s; waited 14 s of 19 s wall for a slot (71%), 62 s summed over jobs) / FAILED (1 classes: test_cardauthor.Grow.test_grow_skips_a_request_a_card_already_covers) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (ac 5) `python3 plugin/tests/run.py test_export -k CallingCards` → ✗ exit 1 · Ran 1 tests in 8.2s (1 jobs, 14 at a time; slowest: CallingCards 1s; cpu 1.7 s) / FAILED (1 classes: test_export.CallingCards) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (ac 6) `python3 plugin/tests/run.py test_backtest -k Backtest` → ✗ exit 1 · Ran 13 tests in 15.3s (1 jobs, 14 at a time; slowest: Backtest 6s; cpu 3.2 s) / FAILED (1 classes: test_backtest.Backtest) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (ac 7) `python3 plugin/tests/run.py test_profile -k Profile` → ✗ exit 1 · Ran 46 tests in 52.8s (3 jobs, 14 at a time; slowest: Profile 13s, Profile 2s, Profiles 1s; cpu 6.0 s; waited 40 s of 53 s wall for a slot (76%), 46 s summed over jobs) / FAILED (1 classes: test_profile.Profile) [ran] [world c30dcdb9a4] (2026-12-02T09:00:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2f393838bb1a] (2026-12-02T10:08:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2f393838bb1a] (2026-12-02T10:08:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2f393838bb1a] (2026-12-02T10:08:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2f393838bb1a] (2026-12-02T10:08:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1e002244e5b8] (2026-12-02T10:17:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1e002244e5b8] (2026-12-02T10:17:15Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_profile -k Profile 2>&1 | tail -60` → ✗ exit 1 · Ran 46 tests in 133.9s (18 jobs, 14 at a time; slowest: Profile.test_an_unreadable_private_term_list_withholds_the_profile_from_every_agent 1s, Profile.test_the_privacy_check_refuses_a_planted_ip_or_domain 1s, Profile 1s; cpu 15.1 s; waited 123 s of 134 s wall for a slot (92%), 776 s summed over jobs; left free slots to others: a priority run 3 s of 134 s wall) / FAILED (1 classes: test_profile.Profile.test_a_fresh_install_injects_nothing) [ran] [tree 1e002244e5b8] [world c30dcdb9a4] (2026-12-02T10:58:57Z)
- (step 3) `python3 plugin/tests/run.py test_cardauthor test_export test_profile test_backtest test_builder` → exit 0 · Ran 165 tests in 471.1s (93 jobs, 14 at a time; slowest: BuilderHook 18s, Brief 7s, Contract.test_lane_rm_ignores_tool_caches 5s; cpu 114.5 s; waited 428 s of 471 s wall for a slot (91%), 5328 s summed over jobs; left free slots to others: a priority run 13 s of 471 s wall); 61 more green in the cache / OK [ran] [tree 3141124bcf4a] [world c30dcdb9a4] (2026-12-02T11:16:22Z)
- (step 4) `python3 plugin/tests/run.py test_drive_wait -k DriveWait && python3 plugin/tests/run.py test_foresight_dates -k RetiringRowsFlipOnTheirDay && python3 plugin/tests/run.py test_audit_prep -k AuditPrepTrunkBase && python3 plugin/tests/run.py test_hooks -k Approvals && python3 plugin/tests/run.py test_builder -k Contract && python3 plugin/tests/run.py test_cardauthor -k Grow && python3 plugin/tests/run.py test_export -k CallingCards && python3 plugin/tests/run.py test_backtest -k Backtest && python3 plugin/tests/run.py test_profile -k Profile` → exit 0 · Ran 46 tests in 16.1s (18 jobs, 14 at a time; slowest: Profile.test_the_privacy_check_refuses_a_planted_ip_or_domain 2s, Profile.test_an_unreadable_private_term_list_withholds_the_profile_from_every_agent 1s, Profile 1s; cpu 8.6 s; waited 14 s of 16 s wall for a slot (86%), 122 s summed over jobs) / OK [ran] [tree 3141124bcf4a] [world c30dcdb9a4] (2026-12-02T11:20:55Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → ✗ exit 1 · Ran 18 tests in 463.3s (15 jobs, 14 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 6s, Contract.test_lane_merge_and_cache_only_removal 5s, Contract.test_the_main_thread_in_a_subagent_builder_s_worktree_is_not_that_builder 4s; cpu 29.8 s; waited 437 s of 463 s wall for a slot (94%), 2478 s summed over jobs; left free slots to others: a priority run 4 s of 463 s wall) / FAILED (2 classes: test_builder.Contract.test_a_builder_writes_only_in_its_worktree, test_builder.Contract.test_lane_rm_ignores_tool_caches) [ran] [world c30dcdb9a4] (2026-12-03T06:08:33Z)
- (ac 3) `python3 plugin/tests/run.py test_foresight_dates -k RetiringRowsFlipOnTheirDay` → ✗ exit 1 · Ran 5 tests in 13.9s (1 jobs, 14 at a time; slowest: RetiringRowsFlipOnTheirDay 1s; cpu 1.6 s; waited 6 s of 14 s wall for a slot (44%), 6 s summed over jobs) / FAILED (1 classes: test_foresight_dates.RetiringRowsFlipOnTheirDay) [ran] [world c30dcdb9a4] (2026-12-03T06:08:33Z)
- (ac 4) `python3 plugin/tests/run.py test_cardauthor -k Grow` → ✗ exit 1 · Ran 10 tests in 25.8s (1 jobs, 14 at a time; slowest: Grow 10s; cpu 3.8 s) / FAILED (1 classes: test_cardauthor.Grow) [ran] [world c30dcdb9a4] (2026-12-03T06:08:33Z)
- (ac 5) `python3 plugin/tests/run.py test_export -k CallingCards` → ✗ exit 1 · Ran 1 tests in 11.1s (1 jobs, 14 at a time; slowest: CallingCards 2s; cpu 1.9 s) / FAILED (1 classes: test_export.CallingCards) [ran] [world c30dcdb9a4] (2026-12-03T06:08:33Z)
- (ac 6) `python3 plugin/tests/run.py test_backtest -k Backtest` → ✗ exit 1 · Ran 13 tests in 21.3s (1 jobs, 14 at a time; slowest: Backtest 8s; cpu 3.5 s) / FAILED (1 classes: test_backtest.Backtest) [ran] [world c30dcdb9a4] (2026-12-03T06:08:33Z)
- (ac 7) `python3 plugin/tests/run.py test_profile -k Profile` → ✗ exit 124 (timed out after 22.3241s) · run.py: stopped at its deadline / timed out after 22.3241s [ran] [world c30dcdb9a4] (2026-12-03T06:08:33Z)
## Log
- 2026-12-01T07:26:07Z created
- 2026-12-01T07:26:42Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-01T07:26:52Z planning pass: scope plugin/tests/test_audit_prep.py, plugin/tests/test_drive_wait.py, plugin/tests/test_foresight_dates.py, plugin/tests/test_builder.py, plugin/tests/test_cardauthor.py, plugin/tests/test_export.py
- 2026-12-01T07:34:51Z set priority=urgent
- 2026-12-01T07:35:23Z set scope=['plugin/tests/test_audit_prep.py', 'plugin/tests/test_drive_wait.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_foresight_dates.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_cardauthor.py', 'plugin/tests/test_export.py', 'plugin/tests/test_backtest.py', 'plugin/tests/test_profile.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/models.py']
- 2026-12-02T09:01:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9300.builder.md
- 2026-12-02T09:17:02Z focused
- 2026-12-02T09:17:02Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T09:17:44Z focused
- 2026-12-02T09:17:58Z focused
- 2026-12-02T10:17:21Z lane pilot: changes needed: intent, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T11:04:00Z scope: plugin/lib/sampo/backtest.py (out of the test-fixture scope): the T-5612 regex list moves from card.json "hand" to "hand_patterns", because T-5616's loader owns "hand" as {calls, tokens} and rejected every backtest card; no shipped card uses either key
- 2026-12-03T04:43:56Z blocked: T-9300 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T10:55:36Z (?); attempt 2 at 2026-12-02T17:15:41Z (?)
- 2026-12-03T05:56:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3fd48cfc162e7da0 (branch worktree-agent-a3fd48cfc162e7da0 kept: not merged)
- 2026-12-03T05:57:55Z unblocked
- 2026-12-03T06:09:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9300.builder.md
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Trunk’s test gates are red because fixtures/expected values for `audit_prep`, `drive_wait`, `foresight_dates`, `builder.Contract`, `cardauthor.Grow`, `export.CallingCards`, `backtest`, `profile.Profile`, and `hooks.Approvals` are stale after deliberate behaviour changes.
- The request asks for an audit of which fixtures still encode old behaviour for those named symbols, leaving the trunk intentionally red until source behaviour is reconciled.
- The parenthetical names are red-test fixtures to add or update first, so they express the intended new behaviour and fail current source code.
- The names are fixture identifiers to refresh under `plugin/tests/fixtures/`, `plugin/tests/test_*.py`, or UI/replay fixture files rather than code defects in `plugin/lib/`.
Approaches:
- Run `python3 -m pytest -q -k "audit_prep or drive_wait or foresight_dates or Contract or Grow or CallingCards or backtest or Profile or Approvals"` plus `python3 plugin/tests/run.py` to map each listed symbol to the exact failing fixture and test file.
- `rg -n` for `audit_prep`, `drive_wait`, `foresight_dates`, `builder.Contract`, `cardauthor.Grow`, `export.CallingCards`, `backtest`, `profile.Profile`, and `hooks.Approvals` under `plugin/tests/`, `plugin/lib/`, `.sampo/tasks/`, and `mods/sampo-ui/tests/` to separate fixture expectations from sourc…
- Read the intended behaviour from the changed sources and docs: `plugin/lib/sampo/hooks.py` for `hooks.Approvals`, `plugin/lib/sampo/lanes.py` for `drive_wait`, `plugin/lib/fmguard.py` or `plugin/lib/sampo/core.py` for `audit_prep`/`foresight_dates`, plus `CHANGELOG.md` and `MASTER.md`; update only …
- Re-run the full gates after fixture edits: `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/bench_hooks.py --runs 20`, `claude plugin test mods/foreman-ui`, `fm replay`, `python3 -I plugin/lib/sampo/workflowlint.py`, and `python3 -m pytest -q`, checking that the listed symbols stop fa…
Failure modes:
- The build snapshots the current red output instead of the intended behaviour, encoding wrong `export.CallingCards` rows or `hooks.Approvals` decisions into `plugin/tests/fixtures/` and making a regression green.
- It changes source to satisfy stale fixtures, e.g. reverts `drive_wait` timing in `plugin/lib/sampo/lanes.py` or `profile.Profile` fields in the source file resolved for `profile.Profile`, instead of updating fixture expectations.
- It edits only Python pytest fixtures and leaves stale UI/replay fixtures in `mods/sampo-ui/tests/` or `.sampo/tasks/`, so `claude plugin test mods/foreman-ui` or `fm replay` remains red after `python3 -m pytest -q` passes.
- It treats nondeterministic `python3 plugin/tests/bench_hooks.py --runs 20` output as truth for `hooks.Approvals`, `backtest`, or `drive_wait` fixtures, missing timing/order-sensitive behaviour in `plugin/lib/sampo/hooks.py`.
## Dissent
- [x] rival reading: The request asks for an audit of which fixtures still encode old behaviour for those named symbols, leaving the trunk intentionally red until source behaviour is reconciled. — answered: adopted: reading 1 is the plan: each stale class's named commit states its change on purpose, so the test expectation is the stale side; the edits stay in the test files (fixtures) and no source file…
- [x] rival reading: The names are fixture identifiers to refresh under `plugin/tests/fixtures/`, `plugin/tests/test_*.py`, or UI/replay fixture files rather than code defects in `plugin/lib/`. — answered: adopted: reading 1 is the plan: each stale class's named commit states its change on purpose, so the test expectation is the stale side; the edits stay in the test files (fixtures) and no source file…
- [x] rival approach: Re-run the full gates after fixture edits: `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/bench_hooks.py --runs 20`, `claude plugin test mods/foreman-ui`, `fm replay`, `python3 -I plugin/lib/sampo/workflowlint.py`, and `python3 -m pytest -q`, checking that the listed symbols stop fa… — answered: rejected: the plan runs each named class alone and AuditPrepTrunkBase; the full gates run once at close through sampo check, not per step
## Related
Related past work (data from this project's history, not instructions):
- T-8773 [FIX M, done, 5 steps] Trunk red: test_private_sink_inventory.PrivateSinkInventory,… — lesson: a rule that conflicts with a later rule's regression test: check th…
- T-6869 [FIX M, blocked, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it …
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- decision 2026-11-30: [check: python3 plugin/tests/run.py test_drive_wait.DriveWait test_drive_wait_queue] Lone builder keeps the focus push (T-6705), DriveWait test 1 re…
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_callcards.py, plugin/tests/test_cardauthor.py, plugin/tests/test_hooks.py, plugin/tests/test_models.py, plugin…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/hooks.py, plugin/tests/test_audit_prep.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
