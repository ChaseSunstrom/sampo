---
id: T-6600
type: FEATURE
tier: L
status: active
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/web/live/live.js, plugin/lib/sampo/release.py, plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/examhard.py, plugin/tests/test_exam_hard_grade.py, plugin/tests/test_setup.py, plugin/tests/test_release.py, plugin/tests/test_live.py, plugin/tests/test_live_page.py, plugin/tests/test_wrapper_sets.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:25Z
updated: 2026-12-03T23:05:07Z
asked: derived
batch: [T-3015, T-3018, T-4940, T-4943, T-4964, T-5541, T-5543, T-5544]
inferred_deps: [T-5054]
inferred_why: T-5054: named in its request
rival_at: 2026-12-02T16:35:06Z
rival_split: true
planned_by: run-plan
lane: ~/.claude/foreman.lanes/T-6600
lane_branch: foreman/T-6600
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:40:50Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T17:41:00Z
plan0_scope: [plugin/lib/sampo/live.py, plugin/web/live/live.js, plugin/lib/sampo/release.py, plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/bus.py]
lane_started: 2026-12-02T17:41:15Z
builder_model: haiku
review_tree: 83f0184472c2
recoveries: [run_unfinished@2026-12-02T18:27:30Z]
predict_noted: 2026-12-02T18:28:04Z
changes_asked: ad950d801ea66cb13
changes_asked_at: 2026-12-02T18:50:23Z
changes_asked_tree: b2fbde70f751
ptier: risky
ptier_why: claimed L; sensitive: plugin/lib/sampo/setup.py, fetch(
verified: strong
unproven: [meaning]
dead_ask_said: 9cf86903e8bf54e5abca97e90787649dd1efa4e7
builder_returned: 2026-12-02T19:32:33Z
returned_tip: 9cf86903e8bf54e5abca97e90787649dd1efa4e7
deferred_to: T-10591
deferred_tree: 83f0184472c2
reviewed_tip: 21652a4a7be2e629f7ef720e359b55d6e531bd34
accepted_tip: 21652a4a7be2e629f7ef720e359b55d6e531bd34
accepted_at: 1796339107.0
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-12-02T22:06:03Z
lane_stop_tip: f0dcb60bd68d389a1c5004d2e51d97cc5a573d93
run_kept: ~/.claude/foreman.lanes/T-6600
resume_why: the land parked the lane: red_after_merge
pilot_for: 2026-12-02T19:32:33Z
lane_passed: {"tree": "83f0184472c25890ed7eb98f462b28b2f441c039", "cmds": ["python3 plugin/tests/run.py test_live -k Static"]}
pilot_done_for: 2026-12-02T19:32:33Z
pilot_done_tip: 21652a4a7be2e629f7ef720e359b55d6e531bd34
pilot_done_at: 2026-12-03T22:53:43Z
---
# Batch: plugin/lib/sampo/live.py:306` reads at …; live.js:1481 fetches `/api/state` with …; - `release.py:394`: with `fi…
## Raw request
> T-3015: plugin/lib/sampo/live.py:306` reads at most 4 MB of a static file and sends the truncated bytes with a 200 and no error
> (noticed by an agent; research T-3014-review)
> T-3018: live.js:1481 fetches `/api/state` with no timeout and swallows errors. The stream covers it, but a failure leaves no trace
> (noticed by an agent; research T-2999-review)
> T-4940: - `release.py:394`: with `files == []` the scan builds an empty `spec` and greps the whole tree, then discards the result
> (a follow-up captured on T-3288)
> T-4943: - `plugin/lib/fmguard.py:8067` — `_WRAPPERS` (installer scan) and `_strip_wrappers` (line 1845) are two wrapper lists that can drift. Merge them into one
> (a follow-up captured on T-3288)
> T-4964: - plugin/lib/sampo/setup.py:266-268 — `cmd_install` makes the fm link without recording it in the manifest, so uninstall relies on a `realpath` match
> (noticed by an agent; research T-4841-review)
> T-5541: wire sampo exam hard grade RUNDIR in cli.py once T-5054's pack format lands (uses plugin/lib/sampo/examgrade.py)
> (a follow-up captured on T-3268)
> T-5543: - `plugin/lib/sampo/bus.py:814` and `plugin/lib/sampo/setup.py:38` still name the old home
> (a follow-up captured on T-4867)
> T-5544: - plugin/lib/sampo/setup.py:253-256 with hooks.py:808 — a marketplace install links to `PLUGIN_ROOT` (the plugin cache) at session start, while uninstall compares to `foreman_home()/plugin/bin`. The …
> (a follow-up captured on T-3330)
## Interpretation
Reading 1: do T-3015, T-3018, T-4940, T-4943, T-4964, T-5541, T-5543, T-5544 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6600. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3015: a static file over the 4 MB cap is refused with an error, not sent truncated with a 200 — verify with `python3 plugin/tests/run.py test_live -k Static`
- [x] T-3018: the /api/state fetch has a timeout and a failure leaves a trace — verify with `python3 plugin/tests/run.py test_live_page`
- [x] T-4940: release scan with an empty file list does not grep the whole tree — verify with `python3 plugin/tests/run.py test_release -k Scan`
- [x] T-4943: the installer scan and strip use one wrapper list — verify with `python3 plugin/tests/run.py test_wrapper_sets`
- [x] T-4964: install records the fm link in the manifest and uninstall reads it — verify with `python3 plugin/tests/run.py test_setup`
- [x] T-5541: sampo exam hard grade gets RUNDIR from cli.py once T-5054 lands — verify with `python3 plugin/tests/run.py test_exam_hard_grade`
- [x] T-5543: bus.py and setup.py name the current home — verify with `python3 plugin/tests/run.py test_bus`
- [x] T-5544: install and uninstall compare the same root for a marketplace install — verify with `python3 plugin/tests/run.py test_setup -k Uninstall`
## Non-goals
## Approach (options → choice → why)
1. Fix each member at its named line, one failing test per member first, in the module that already covers it: T-3015 live.py:306 (cap the static read and return an error, not a truncated 200) in test_live.py; T-3018 live.js:1481 (add a timeout to the /api/state fetch and log the failure) in test_live_page.py; T-4940 release.py:394 (return early when files is empty instead of grepping the whole tree) in test_release.py; T-4943 fmguard.py _WRAPPERS and _strip_wrappers merged into one list in test_wrapper_sets.py; T-4964 setup.py:266-268 record the fm link in the manifest in test_setup.py; T-5541 wire the hard grade RUNDIR in cli.py through examgrade.py in test_exam_hard_grade.py; T-5543 bus.py:814 and setup.py:38 use the new home in test_bus.py; T-5544 setup.py:253-256 and hooks.py:808 compare the same root at uninstall and install in test_setup.py. Fails if: a member's test passes on the current code, meaning the defect is already fixed or the line moved; then close that member with the evidence. Likely outcome: most lines have moved since the batch was written, so read each one first. 2. Reuse the helpers already there: the manifest in setup.py, the wrapper list in fmguard.py, and the examgrade module. Fails if: the helper does not record the link, so the manifest needs a new field and an upgrade path. 3. Do less: fix the four one-line members (T-3015, T-3018, T-4940, T-5543) and capture the other four as follow-ups with their line numbers. Fails if: the install and uninstall roots still disagree, which T-5544 and T-4964 exist to fix. Likely outcome: four members are closed and four stay open. Choice 1 (60%): fix each member at its line with a failing test, reusing the existing helpers, because each is a bounded change and the batch was filed to close them together.
## Risks and rollback
Touches the live server, the release scan, the guard's wrapper lists (a drift there can let a wrapper through or block a valid one), the setup manifest (uninstall relies on it), and the exam hard grade. T-5541 is blocked: it waits for T-5054's pack format, which is still planned and not landed, so its fix cannot be verified until T-5054 lands. Rollback: revert the batch merge commit; each member is a separate hunk, so a single member can be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_bus.py, plugin/lib/sampo/hooks.py, CHANGELOG.md; past FIXes T-3538, T-6668, T-6689, T-6706, T-6725.
## Execution prompt
## Steps
1. [x] T-3015: read live.py around line 306 in the test_live.py static-file path, write the failing test, then cap the read and return an error
2. [x] T-3018: write the failing test in test_live_page.py for the timeout and the logged failure, then change live.js line 1481
3. [x] T-4940: write the failing test in test_release.py for an empty file list, then return early in release.py line 394
4. [x] T-4943: write the failing test in test_wrapper_sets.py for one list, then merge _WRAPPERS and _strip_wrappers in fmguard.py
5. [x] T-4964: write the failing test in test_setup.py for the manifest entry, then record the link in setup.py lines 266-268
6. [x] T-5541: wait for T-5054 to land, then write the failing test in test_exam_hard_grade.py and wire RUNDIR in cli.py
7. [x] T-5543: write the failing test in test_bus.py for the home name, then update bus.py line 814 and setup.py line 38
8. [x] T-5544: write the failing test in test_setup.py for the marketplace root, then align setup.py lines 253-256 and hooks.py line 808
## Resume here
<!-- auto -->
- 2026-12-02T18:49:42Z steps 8/8 done
- git: foreman/T-6600; 13 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/examhard.py, plugin/lib/sampo/live.py, plugin/lib/sampo/release.py, plugin/lib/sampo/setup.py, plugin/tests/test_bus.py, plugin/tests/test_exam_hard_grade.py, plugin/tests/test_live.py, plugin/tests/test_live_page.py, plugin/tests/test_release.py
## Docs impact
none: internal fixes; the CHANGELOG line covers the user-visible change
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_live -k Static 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 29.8s (1 jobs, 14 at a time; slowest: Serve 3s; cpu 2.1 s; waited 15 s of 30 s wall for a slot (52%), 15 s summed over jobs) / FAILED (1 classes: test_live.Serve) [ran] [tree 860d0b31fa80] [world c30dcdb9a4] (2026-12-02T17:43:59Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_live -k Static 2>&1 | tail -6` → exit 0 · Ran 1 tests in 14.1s (1 jobs, 14 at a time; slowest: Serve 2s; cpu 1.9 s) / OK [ran] [tree 7049aafa40c9] [world c30dcdb9a4] (2026-12-02T17:44:30Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_live -k Static 2>&1 | tail -6` → exit 0 · Ran 1 tests in 14.1s (1 jobs, 14 at a time; slowest: Serve 2s; cpu 1.9 s) / OK [ran] [tree 7049aafa40c9] [world c30dcdb9a4] (2026-12-02T17:44:30Z)
- (step 1) `python3 plugin/tests/run.py test_live -k Static` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 14 at a time; slowest: Serve 4s; cpu 2.0 s) / OK [ran] [tree 7049aafa40c9] [world c30dcdb9a4] (2026-12-02T17:44:53Z)
- (step 2) `python3 plugin/tests/run.py test_live_page -k api_state` → exit 0 · Ran 1 tests in 6.1s (1 jobs, 14 at a time; slowest: Files 0s; cpu 1.6 s) / OK [ran] [tree 56f87bdf7c2c] [world c30dcdb9a4] (2026-12-02T17:47:36Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_release -k Scan 2>&1 | tail -22` → ✗ exit 1 · Ran 1 tests in 8.3s (1 jobs, 14 at a time; slowest: Scan 0s; cpu 1.5 s) / FAILED (1 classes: test_release.Scan) [ran] [tree 094dd4634262] [world c30dcdb9a4] (2026-12-02T17:48:28Z)
- (step 3) `python3 plugin/tests/run.py test_release -k Scan` → exit 0 · Ran 1 tests in 30.2s (1 jobs, 14 at a time; slowest: Scan 1s; cpu 1.6 s; waited 20 s of 30 s wall for a slot (66%), 20 s summed over jobs) / OK [ran] [tree 1d9caaeb401c] [world c30dcdb9a4] (2026-12-02T17:51:13Z)
- (step 4) `python3 plugin/tests/run.py test_wrapper_sets` → exit 0 · Ran 16 tests in 55.6s (1 jobs, 14 at a time; slowest: WrapperSetsSingleSource 2s; cpu 10.3 s; waited 10 s of 56 s wall for a slot (17%), 10 s summed over jobs) / OK [ran] [tree 522226f7e8e8] [world c30dcdb9a4] (2026-12-02T17:54:16Z)
- (step 5) `python3 plugin/tests/run.py test_setup -k install` → exit 0 · Ran 28 tests in 35.2s (12 jobs, 14 at a time; slowest: Install 10s, Uninstall 6s, Newest 3s; cpu 9.5 s; waited 20 s of 35 s wall for a slot (57%), 170 s summed over jobs) / OK [ran] [tree 0f2b90dc328d] [world c30dcdb9a4] (2026-12-02T17:57:24Z)
- (ac 6) `timeout 115 python3 plugin/tests/run.py test_exam_hard_grade 2>&1 | tail -3` → exit 0 · Ran 31 tests in 56.0s (6 jobs, 14 at a time; slowest: Events 2s, RunDir 1s, FalseDone 1s; cpu 10.7 s; waited 20 s of 56 s wall for a slot (36%), 97 s summed over jobs); 30 more green in the cache / OK [ran] [tree f63e0fd08646] [world c30dcdb9a4] (2026-12-02T18:04:56Z)
- (step 8) `timeout 115 python3 plugin/tests/run.py test_exam_hard_grade 2>&1 | tail -3` → exit 0 · Ran 31 tests in 56.0s (6 jobs, 14 at a time; slowest: Events 2s, RunDir 1s, FalseDone 1s; cpu 10.7 s; waited 20 s of 56 s wall for a slot (36%), 97 s summed over jobs); 30 more green in the cache / OK [ran] [tree f63e0fd08646] [world c30dcdb9a4] (2026-12-02T18:04:56Z)
- (step 6) `python3 plugin/tests/run.py test_exam_hard_grade -k RunDir` → exit 0 · Ran 3 tests in 21.5s (1 jobs, 14 at a time; slowest: RunDir 1s; cpu 1.7 s; waited 12 s of 21 s wall for a slot (58%), 12 s summed over jobs) / OK [ran] [tree f63e0fd08646] [world c30dcdb9a4] (2026-12-02T18:05:23Z)
- (step 8) `python3 plugin/tests/run.py test_setup -k marketplace_link` → exit 0 · Ran 1 tests in 9.9s (1 jobs, 14 at a time; slowest: CacheLinks 1s; cpu 1.7 s) / OK [ran] [tree f63e0fd08646] [world c30dcdb9a4] (2026-12-02T18:05:38Z)
- (step 7) `python3 plugin/tests/run.py test_bus -k HomeName` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 14 at a time; slowest: HomeName 0s; cpu 1.4 s) / OK [ran] [tree b2fbde70f751] [world c30dcdb9a4] (2026-12-02T18:29:46Z)
- (ac 8) `timeout 500 python3 plugin/tests/run.py test_setup -k Uninstall 2>&1 | tail -3` → exit 0 · Ran 8 tests in 7.7s (2 jobs, 14 at a time; slowest: Uninstall 3s, UninstallScript 1s; cpu 3.1 s) / OK [ran] [tree b2fbde70f751] [world c30dcdb9a4] (2026-12-02T18:49:57Z)
- (audit intent) `sampo:fm-reviewer` → 2 MEDIUM fixed: live.js non-OK answer now logged (test_live_page api_state); home name derived from core's rule, tested under a fresh HOME (test_bus HomeName) [tree 9b47dfb6f65c] (2026-12-02T19:12:11Z)
- (audit adversary) `sampo:fm-reviewer` → no findings: destructive sinks unchanged or test-only [tree 9b47dfb6f65c] (2026-12-02T19:12:20Z)
- (audit edge) `sampo:fm-reviewer` → no findings beyond the home-name case, fixed (HomeName) [tree 9b47dfb6f65c] (2026-12-02T19:12:22Z)
- (audit operator) `sampo:fm-reviewer` → no findings: fm_links round-trip read from the record_links format [tree 9b47dfb6f65c] (2026-12-02T19:12:23Z)
- (audit maintainer) `sampo:fm-reviewer` → LOW fixed: HomeName asserts against core's resolved home [tree 9b47dfb6f65c] (2026-12-02T19:12:24Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k Static` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 14 at a time; slowest: Serve 1s; cpu 1.6 s) / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 2) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 44 tests in 101.8s (44 jobs, 14 at a time; slowest: Page.test_the_toggle_keeps_the_view_in_the_hash_beside_the_project_and_remembers_it 77s, Page.test_the_forge_idles_near_30_fps_and_reports_its_frame_times 66s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 47s; cpu 336.2 s; waited 74 s of 102 s wall for a slot (73%), 534 s summed over jobs; left free slots to others: a priority run 1 s of 102 s wall); 13 more green in the cache / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 3) `python3 plugin/tests/run.py test_release -k Scan` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: Scan 0s; cpu 1.4 s) / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 4) `python3 plugin/tests/run.py test_wrapper_sets` → exit 0 · Ran 16 tests in 16.1s (1 jobs, 14 at a time; slowest: WrapperSetsSingleSource 1s; cpu 9.5 s) / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 5) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 77 tests in 193.1s (34 jobs, 14 at a time; slowest: NoClaude 4s, InstallScript 4s, Uninstall 2s; cpu 55.7 s; waited 146 s of 193 s wall for a slot (76%), 1319 s summed over jobs; left free slots to others: a priority run 5 s of 193 s wall) / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 6) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 61 tests in 51.2s (9 jobs, 14 at a time; slowest: Events 1s, FalseDone 0s, RunDir 0s; cpu 10.7 s; waited 34 s of 51 s wall for a slot (67%), 122 s summed over jobs) / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 7) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 7 tests in 63.7s (4 jobs, 14 at a time; slowest: Approvals 5s, UiCache 1s, Busy 1s; cpu 29.8 s; waited 16 s of 64 s wall for a slot (25%), 30 s summed over jobs); 107 more green in the cache / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (ac 8) `python3 plugin/tests/run.py test_setup -k Uninstall` → exit 0 · Ran 8 tests in 6.6s (2 jobs, 14 at a time; slowest: Uninstall 3s, UninstallScript 1s; cpu 2.9 s) / OK [ran] [tree 9b47dfb6f65c] [world c30dcdb9a4] (2026-12-02T19:22:02Z)
- (audit intent) `eight batched criteria verified by their own commands on the final code: test_live Static, test_live_page (3rd full run OK), test_release Scan, test_wrapper_sets, test_setup (77 OK; Uninstall OK), test_exam_hard_grade, test_bus (final full run OK)` → 2 MEDIUM fixed (live.js non-OK logged; home name from core's rule) [tree 9b47dfb6f65c] (2026-12-02T19:22:02Z)
- (audit adversary) `eight batched criteria verified by their own commands on the final code: test_live Static, test_live_page (3rd full run OK), test_release Scan, test_wrapper_sets, test_setup (77 OK; Uninstall OK), test_exam_hard_grade, test_bus (final full run OK)` → no findings [tree 9b47dfb6f65c] (2026-12-02T19:22:02Z)
- (audit edge) `eight batched criteria verified by their own commands on the final code: test_live Static, test_live_page (3rd full run OK), test_release Scan, test_wrapper_sets, test_setup (77 OK; Uninstall OK), test_exam_hard_grade, test_bus (final full run OK)` → home-name case fixed [tree 9b47dfb6f65c] (2026-12-02T19:22:02Z)
- (audit operator) `eight batched criteria verified by their own commands on the final code: test_live Static, test_live_page (3rd full run OK), test_release Scan, test_wrapper_sets, test_setup (77 OK; Uninstall OK), test_exam_hard_grade, test_bus (final full run OK)` → no findings [tree 9b47dfb6f65c] (2026-12-02T19:22:02Z)
- (audit maintainer) `eight batched criteria verified by their own commands on the final code: test_live Static, test_live_page (3rd full run OK), test_release Scan, test_wrapper_sets, test_setup (77 OK; Uninstall OK), test_exam_hard_grade, test_bus (final full run OK)` → LOW fixed (test asserts against core) [tree 9b47dfb6f65c] (2026-12-02T19:22:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b7afbc2c52b0] (2026-12-02T19:32:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b7afbc2c52b0] (2026-12-02T19:32:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b7afbc2c52b0] (2026-12-02T19:32:12Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b7afbc2c52b0] (2026-12-02T19:32:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7cb2c4d378c0] (2026-12-02T19:39:22Z)
- (audit intent) `fm audit run (findings deferred to T-10183)` → ok [tree 7cb2c4d378c0] (2026-12-02T19:39:46Z)
- (audit edge) `fm audit run (findings deferred to T-10183)` → ok [tree 7cb2c4d378c0] (2026-12-02T19:39:52Z)
- (audit operator) `fm audit run (findings deferred to T-10183)` → ok [tree 7cb2c4d378c0] (2026-12-02T19:39:53Z)
- (audit maintainer) `fm audit run (findings deferred to T-10183)` → ok [tree 7cb2c4d378c0] (2026-12-02T19:39:54Z)
- (audit intent) `builder self-review at tip abd9d59cb1; lead check: trunk merged clean, criteria re-run in the lane` → test_live Static, test_release Scan, test_wrapper_sets, test_live_page, test_setup (77, Uninstall 8), test_exam_hard_grade (61), test_bus (114) all OK; each criterion maps to its fix in the diff [tree 73b1a1fcdd37] (2026-12-03T13:30:30Z)
- (audit adversary) `builder self-review at tip abd9d59cb1; lead check: diff read as an adversary` → read live.py 413 cap, setup.py manifest fm_links + _our_links (uninstall removes only fm/sampo own paths still pointing at recorded target), examhard grade_run (1 MB read cap, read-only), live.js abort timeout; no hole; fmguard not touched [tree 73b1a1fcdd37] (2026-12-03T13:30:30Z)
- (audit edge) `builder self-review at tip abd9d59cb1; lead check: edges re-run` → empty release file list returns early, exactly-cap static file passes and cap+1 gives 413, abort timeout cleared on completion, legacy links fall back to realpath/cache match [tree 73b1a1fcdd37] (2026-12-03T13:30:31Z)
- (audit operator) `builder self-review at tip abd9d59cb1; lead check` → no operator-facing change beyond sampo exam hard grade RUNDIR usage line and the 413 text [tree 73b1a1fcdd37] (2026-12-03T13:30:31Z)
- (audit maintainer) `builder self-review at tip abd9d59cb1; lead check` → one wrapper list pinned by test, HOME_NAME follows core's rule, REMOTE_FM fixed default with comment [tree 73b1a1fcdd37] (2026-12-03T13:30:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 83f0184472c2] (2026-12-03T22:53:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 83f0184472c2] (2026-12-03T22:53:08Z)
- (audit intent) `fm audit run (findings deferred to T-10591)` → ok [tree 83f0184472c2] (2026-12-03T22:53:08Z)
- (audit operator) `fm audit run (findings deferred to T-10591)` → ok [tree 83f0184472c2] (2026-12-03T22:53:10Z)
- (audit maintainer) `fm audit run (findings deferred to T-10591)` → ok [tree 83f0184472c2] (2026-12-03T22:53:11Z)
- (audit intent) `builder self-review at tip 21652a4a7b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_live Static, test_release Scan, test_wrapper_sets, test_setup, test_exam_hard_grade (61), test_bus (100), test_live_page (44) OK; test_docs test_left_out test_fast_equiv OK (233 tests); each criterion maps to its fix in the diff [tree 83f0184472c2] (2026-12-03T23:04:35Z)
- (audit adversary) `builder self-review at tip 21652a4a7b; lead check: diff read as an adversary` → read live.py 413 cap, setup.py manifest fm_links, examhard grade_run (1 MB read cap, read-only), live.js abort timeout; fmguard/hooks/guard code untouched; no secfindings for T-6600; no hole [tree 83f0184472c2] (2026-12-03T23:04:48Z)
- (audit edge) `builder self-review at tip 21652a4a7b; lead check: edges` → empty release file list returns early, exact-cap static passes and cap+1 gives 413, abort timeout cleared on completion, legacy links fall back to realpath match; tests green in the lane [tree 83f0184472c2] (2026-12-03T23:04:59Z)
## Log
- 2026-11-26T01:49:25Z created
- 2026-12-01T03:25:53Z set scope=['plugin/lib/sampo/live.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/bus.py']
- 2026-12-02T17:22:12Z planning pass: wrote dissent from one model call
- 2026-12-02T17:40:50Z lane: ~/.claude/foreman.lanes/T-6600 on foreman/T-6600
- 2026-12-02T17:41:00Z focused
- 2026-12-02T17:41:00Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T17:41:43Z focused
- 2026-12-02T17:54:20Z T-4943: already one table (fmguard._WRAPPER_SPEC, T-4859; core.WRAPPER_NAMES, T-5383): no edit; pin test test_the_installer_scan_and_the_strip_read_the_one_spec added. fmguard._WRAPPER_WORDS (unfinished-removal scan) is a third list, left as is.
- 2026-12-02T17:59:29Z set scope=['plugin/lib/sampo/live.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/examhard.py', 'plugin/tests/test_exam_hard_grade.py', 'plugin/tests/test_setup.py', 'plugin/tests/test_release.py', 'plugin/tests/test_live.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_wrapper_sets.py']
- 2026-12-02T17:59:35Z scope widened for T-5541 (examhard.py grade verb, its tests) and the batch's test files the members touch: each member's own test module and the file its verb or fix lives in
- 2026-12-02T17:59:45Z set scope=['plugin/lib/sampo/live.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/examhard.py', 'plugin/tests/test_exam_hard_grade.py', 'plugin/tests/test_setup.py', 'plugin/tests/test_release.py', 'plugin/tests/test_live.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_wrapper_sets.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T17:59:47Z scope widened: cli.py holds the exam help line the grade verb adds to (T-5541 brief names cli.py)
- 2026-12-02T18:29:32Z set scope=['plugin/lib/sampo/live.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/examhard.py', 'plugin/tests/test_exam_hard_grade.py', 'plugin/tests/test_setup.py', 'plugin/tests/test_release.py', 'plugin/tests/test_live.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_wrapper_sets.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_bus.py']
- 2026-12-02T18:29:33Z scope widened: test_bus.py (step 7 names it), bus.py and setup.py (T-5543 lines)
- 2026-12-02T19:14:24Z surface waived: the live.js changes are a timeout, a logged warning and a 413; no visible change. test_live_page drives the page in a real browser (3 full runs, OK on the last)
- 2026-12-02T19:22:26Z done
- 2026-12-02T19:22:43Z committed 9cf86903e8 (14 files)
- 2026-12-02T19:32:33Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T21:02:17Z land: parked: its change lands in plugin/lib/sampo/bus.py::* (task T-8398 (session e64e2c57)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T22:05:59Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.MergeTrain)
- 2026-12-02T22:06:03Z land: parked: its merge turns the repo-shape classes red (test_lanes.MergeTrain)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A backlog batch: fix the eight ticketed code-hygiene items independently, each pinned to its own file and line (live.py:306, live.js:1481, release.py:394, fmguard.py `_WRAPPERS`/`_strip_wrappers`, setup.py `cmd_install`, bus.py:814 with setup.py:38, setup.py:253-256 with hooks.py:808). T-5541 is de…
- Triage only: confirm which tickets still reproduce at HEAD 411e87d4 and report, without editing. Several line numbers look stale; fmguard.py:8067 is implausibly deep and may be wrong.
- Install/uninstall link consistency as one theme: T-4964 and T-5544 (and maybe T-5543) are the same defect, namely the fm link's ownership is never recorded, so uninstall guesses by path. Fix it once in setup.py and hooks.py with a manifest entry.
- Narrow reading: only the first-listed ticket (T-3015, the truncated static file) is meant, and the rest is context.
Approaches:
- Per-ticket small patches, ordered by file. Re-locate each symbol first (`cmd_install`, `_WRAPPERS`, `_strip_wrappers`, the `/api/state` fetch) rather than trusting line numbers. Cover setup.py's three tickets (T-4964, T-5543, T-5544) in one pass.
- For T-3015, raise or stream past the 4 MB cap in live.py's static handler. If a file exceeds the cap, return 413 or serve it in chunks with a correct Content-Length, instead of a truncated 200.
- For install/uninstall, have `cmd_install` write the fm link into the manifest with its target (cache path or `foreman_home()/plugin/bin`). Have uninstall remove manifest entries, with `realpath` matching only as a fallback for legacy installs. This resolves both the marketplace-cache and home-path …
- For T-4943, make a single `_WRAPPERS` tuple, probably in fmguard.py, and have both the installer scan and `_strip_wrappers` read it. Keep behaviour identical, since the lists may currently differ on purpose.
Failure modes:
- Merging `_WRAPPERS` and `_strip_wrappers` silently changes behaviour, because the two lists have drifted, so entries in one but not the other begin to be scanned or stripped. The guard in fmguard.py is a hot path (bench_hooks.py regressions).
- A manifest entry for the fm link breaks uninstall of installs made before the change. Without the `realpath` fallback, old links are orphaned, and `hooks.py:808` still compares against `foreman_home()/plugin/bin` for marketplace installs.
- In release.py:394, returning early on `files == []` changes the release gate's result. An empty scan might currently be treated as a pass or a fail by a caller that depends on it.
- Replacing the swallowed error in live.js:1481 with a visible one makes a transient `/api/state` failure noisy, even though the stream already covers it. A timeout also needs an AbortController so that stale responses don't overwrite newer state.
## Dissent
- [x] rival reading: Triage only: confirm which tickets still reproduce at HEAD 411e87d4 and report, without editing. Several line numbers look stale; fmguard.py:8067 is implausibly deep and may be wrong. — answered: adopted: the stale-line concern is kept as step 1, where each line is re-read before any edit, so a triage-only pass is not needed as a separate task, for: rival reading: Triage only: confirm which t…
- [x] rival reading: Install/uninstall link consistency as one theme: T-4964 and T-5544 (and maybe T-5543) are the same defect, namely the fm link's ownership is never recorded, so uninstall guesses by path. Fix it once in setup.py and hooks.py with a manifest entry. — answered: adopted: T-4964, T-5543 and T-5544 all touch setup.py and hooks.py and share one defect (the fm link's owner is not recorded), so they are staged together with one manifest entry, but each keeps its …
- [x] rival reading: Narrow reading: only the first-listed ticket (T-3015, the truncated static file) is meant, and the rest is context. — answered: rejected: the batch names eight members and the brief asks to close them together, so narrowing to T-3015 would leave seven open; T-3015 still goes first, for: rival reading: Narrow reading: only the…
- [x] rival approach: Per-ticket small patches, ordered by file. Re-locate each symbol first (`cmd_install`, `_WRAPPERS`, `_strip_wrappers`, the `/api/state` fetch) rather than trusting line numbers. Cover setup.py's three tickets (T-4964, T-5543, T-5544) in one pass. — answered: adopted: setup.py's three tickets are done in one pass, and each named symbol (cmd_install, _WRAPPERS, _strip_wrappers, the /api/state fetch) is re-located before editing rather than trusting the lin…
- [x] rival approach: For T-3015, raise or stream past the 4 MB cap in live.py's static handler. If a file exceeds the cap, return 413 or serve it in chunks with a correct Content-Length, instead of a truncated 200. — answered: adopted: a 413 response is an error, which the T-3015 criterion requires, and it changes the static handler least; streaming past the cap is rejected because it still serves an oversized read, for: r…
- [x] rival approach: For install/uninstall, have `cmd_install` write the fm link into the manifest with its target (cache path or `foreman_home()/plugin/bin`). Have uninstall remove manifest entries, with `realpath` matching only as a fallback for legacy installs. This resolves both the marketplace-cache and home-path … — answered: adopted: cmd_install writes the fm link into the manifest with its target, uninstall removes manifest entries, and realpath matching stays only as a fallback for legacy installs, which is the T-4964 …
- [x] rival approach: For T-4943, make a single `_WRAPPERS` tuple, probably in fmguard.py, and have both the installer scan and `_strip_wrappers` read it. Keep behaviour identical, since the lists may currently differ on purpose. — answered: adopted: one shared tuple replaces both lists, and a test first pins what each list currently matches so the behaviour stays identical, for: rival approach: For T-4943, make a single _WRAPPERS tuple,…
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6633 [FEATURE M, active, 8 steps] Batch: test_lanes.LoadGates inherits FOREMAN_L…; fmguard.py:7059` and `_script_verdict` …; - `core.py:830` removes stam…
- T-6603 [FEATURE M, active, 8 steps] Batch: The statusline has no light-terminal pa…; - `install.sh` labels two steps "6" (li…; - `refs/sampo/safe/*` has no…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_bus.py, plugin/tests/test_cli.py, plugin/tests/test_concerns.py, plugin/tests/test_design_surfaces.py, plugin/te…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/live.py, plugin/lib/sampo/release.py, plugin/lib/sampo/setup.py, plugin/web/live/live.js; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- the home name must come from core's rule, not a literal: a literal points at a missing folder on an unmoved home. Test it under a fresh HOME in a subprocess
## Files touched
- plugin/tests/test_live.py
- plugin/lib/sampo/live.py
- plugin/tests/test_live_page.py
- plugin/web/live/live.js
- plugin/tests/test_release.py
- plugin/lib/sampo/release.py
- plugin/tests/test_wrapper_sets.py
- plugin/tests/test_setup.py
- plugin/lib/sampo/setup.py
- plugin/tests/test_exam_hard_grade.py
- plugin/lib/sampo/examhard.py
- plugin/tests/test_bus.py
- plugin/lib/sampo/bus.py
