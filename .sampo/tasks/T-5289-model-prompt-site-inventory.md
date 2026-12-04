---
id: T-5289
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_prompt_site_inventory.py]
depends_on: []
source: user
created: 2026-11-19T06:13:37Z
updated: 2026-11-26T08:45:02Z
parent: T-4333
big_key: prompts
big_sig: 17edda0f
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5289
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T17:32:04Z
plan0_scope: [plugin/tests/test_prompt_site_inventory.py]
review_tree: 83b658cd8a94
changes_asked: a78049d6b766f88b4
changes_asked_at: 2026-11-25T17:51:05Z
changes_asked_tree: 83b658cd8a94
ptier: trivial
ptier_why: tests only
verified: strong
---
# Model prompt site inventory
## Raw request
> Child prompts of T-4333 (Inventories as tests): Model prompt site inventory
## Interpretation
T-4333's Design, the interfaces this child touches:
- none names its files: read T-4333's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] a test walks plugin/lib with ast and lists every model prompt site keyed (file, function): a call to models.complete or another models entry that sends messages, and a subprocess argv that runs claude with -p; a new site fails until it is listed with a reason, a synthetic new models.complete call and a synthetic claude -p argv are caught, and a stale entry fails — verify with `python3 plugin/tests/run.py test_prompt_site_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write plugin/tests/test_prompt_site_inventory.py: find the models entry points that send a prompt (models.complete and the functions that reach its transport), then every call to them through import aliases and every subprocess argv headed claude with -p, including a name bound to the argv list
2. [x] run it, list each site with its reason (the model the user configured; a host named by its profile, never by address), and add the negative controls and the stale-entry check
## Resume here
<!-- auto -->
- 2026-11-25T17:50:14Z steps 2/2 done
- git: foreman/T-5289; 1 uncommitted: plugin/tests/test_prompt_site_inventory.py
- touched since last checkpoint: plugin/tests/test_prompt_site_inventory.py
- ruled out: a scanner bug, since the call sits in models.py itself
- ruled out: a scanner miss (it is in net_functions)
- failures met: failed class: test_prompt_site_inventory.promptsiteinventory.test_every_network_or_proces…
## Docs impact
none: the test module docstring lists the CLI heads, limits and reasons; no user-facing doc describes the inventory
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_prompt_site_inventory 2>&1 | tail -40` → exit 0 · Ran 9 tests in 38.2s (1 jobs, 16 at a time; slowest: PromptSiteInventory 25s; cpu 35.9 s) / OK [ran] [tree a7292706e2e8] [world c30dcdb9a4] (2026-11-25T17:34:51Z)
- (step 1) `python3 plugin/tests/run.py test_prompt_site_inventory 2>&1 | tail -40` → exit 0 · Ran 9 tests in 38.2s (1 jobs, 16 at a time; slowest: PromptSiteInventory 25s; cpu 35.9 s) / OK [ran] [tree a7292706e2e8] [world c30dcdb9a4] (2026-11-25T17:34:51Z)
- (step 1) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 9 more green in the cache / OK [ran] [tree 0539d15606c6] [world c30dcdb9a4] (2026-11-25T17:36:06Z)
- (step 2) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 9 tests in 25.0s (9 jobs, 16 at a time; slowest: PromptSiteInventory.test_entries_include_complete_and_embed 8s, PromptSiteInventory.test_every_site_is_listed 8s, PromptSiteInventory.test_stale_entry_is_reported 8s; cpu 29.2 s; waited 20 s of 25 s wall for a slot (81%), 104 s summed over jobs) / OK [ran] [tree 0539d15606c6] [world c30dcdb9a4] (2026-11-25T17:36:36Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prompt_site_inventory 2>&1 | tail -60` → exit 0 · Ran 12 tests in 18.1s (12 jobs, 16 at a time; slowest: PromptSiteInventory.test_entries_include_complete_and_embed 8s, PromptSiteInventory.test_every_site_is_listed_and_none_is_stale 8s, PromptSiteInventory.test_stale_entry_fails_the_same_check 7s; cpu 23.1 s; waited 9 s of 18 s wall for a slot (51%), 84 s summed over jobs; left free slots to others: a priority run 4 s of 18 s wall) / OK [ran] [tree 42b97099c1b8] [world c30dcdb9a4] (2026-11-25T17:40:14Z)
- (step 1) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 12 tests in 23.5s (12 jobs, 16 at a time; slowest: PromptSiteInventory.test_entries_include_complete_and_embed 8s, PromptSiteInventory.test_every_site_is_listed_and_none_is_stale 8s, PromptSiteInventory.test_stale_entry_fails_the_same_check 8s; cpu 23.5 s; waited 16 s of 24 s wall for a slot (70%), 121 s summed over jobs) / OK [ran] [tree 42b97099c1b8] [world c30dcdb9a4] (2026-11-25T17:40:42Z)
- (step 2) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 12 tests in 18.4s (12 jobs, 16 at a time; slowest: PromptSiteInventory.test_entries_include_complete_and_embed 8s, PromptSiteInventory.test_every_site_is_listed_and_none_is_stale 8s, PromptSiteInventory.test_stale_entry_fails_the_same_check 7s; cpu 23.6 s; waited 17 s of 18 s wall for a slot (91%), 97 s summed over jobs) / OK [ran] [tree 42b97099c1b8] [world c30dcdb9a4] (2026-11-25T17:41:01Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prompt_site_inventory` → ✗ exit 1 · Ran 13 tests in 18.6s (13 jobs, 16 at a time; slowest: PromptSiteInventory.test_every_network_or_process_function_in_models_is_classified 8s, PromptSiteInventory.test_every_site_is_listed_and_none_is_stale 7s, PromptSiteInventory.test_entries_include_complete_and_embed 7s; cpu 30.1 s; waited 16 s of 19 s wall for a slot (86%), 98 s summed over jobs; left free slots to others: a priority run 12 s of 19 s wall) / FAILED (1 classes: test_prompt_site_inventory.PromptSiteInventory.test_every_network_or_process_function_in_models_is_classified) [ran] [tree ae43b5ae74b1] [world c30dcdb9a4] (2026-11-25T17:45:38Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 13 tests in 18.4s (13 jobs, 16 at a time; slowest: PromptSiteInventory.test_stale_entry_fails_the_same_check 8s, PromptSiteInventory.test_entries_include_complete_and_embed 8s, PromptSiteInventory.test_every_network_or_process_function_in_models_is_classified 8s; cpu 32.1 s; waited 9 s of 18 s wall for a slot (48%), 29 s summed over jobs) / OK [ran] [tree 83b658cd8a94] [world c30dcdb9a4] (2026-11-25T17:46:29Z)
- (step 1) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 13 tests in 35.7s (13 jobs, 16 at a time; slowest: PromptSiteInventory.test_stale_entry_fails_the_same_check 8s, PromptSiteInventory.test_every_network_or_process_function_in_models_is_classified 8s, PromptSiteInventory.test_every_site_is_listed_and_none_is_stale 8s; cpu 48.6 s; waited 15 s of 36 s wall for a slot (41%), 74 s summed over jobs) / OK [ran] [tree 83b658cd8a94] [world c30dcdb9a4] (2026-11-25T17:47:08Z)
- (step 2) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 13 more green in the cache / OK [ran] [tree 83b658cd8a94] [world c30dcdb9a4] (2026-11-25T17:47:21Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prompt_site_inventory 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|FAILED" | head -20` → ✗ exit 1 · Ran 17 tests in 18.6s (17 jobs, 16 at a time; slowest: PromptSiteInventory.test_every_network_or_process_function_in_models_is_classified 8s, PromptSi … s; waited 9 s of 19 s wall for a slot (48%), 82 s summed over jobs) / FAILED (4 classes: test_prompt_site_inventory.PromptSiteInventory.test_a_from_imported_process_call_is_classified, test_prompt_site_inventory.PromptSiteInventory.test_an_aliased_process_call_is_classified, test_prompt_site_inventory.PromptSiteInventory.test_claude_argv_inside_models_is_caught, test_prompt_site_inventory.PromptSiteInventory.test_gemini_prompt_flag_is_caught) [ran] [tree 695a9c4471a2] [world c30dcdb9a4] (2026-11-25T17:51:48Z)
- (step 2) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · Ran 17 tests in 31.9s (17 jobs, 16 at a time; slowest: PromptSiteInventory.test_entries_include_complete_and_embed 8s, PromptSiteInventory.test_stale_entry_fails_the_same_check 8s, PromptSiteInventory.test_every_site_is_listed_and_none_is_stale 7s; cpu 40.5 s; waited 8 s of 32 s wall for a slot (25%), 56 s summed over jobs) / OK [ran] [tree ad083ce4e9ba] [world c30dcdb9a4] (2026-11-25T17:53:01Z)
- (ac 1) `python3 plugin/tests/run.py test_prompt_site_inventory` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:53:01Z [ran] [tree ad083ce4e9ba] [world c30dcdb9a4] (2026-11-25T17:53:29Z)
- (audit intent) `fm-reviewer pass on the audit brief; its MEDIUM and LOW findings were fixed test-first (4 red controls, then green; 17/17 green, real scan unchanged at 37 sites)` → reviewer LOW fixed: _synthetic now asserts assertInventory and names the key; unused entries call removed. Met: walk keyed (file, function), new site fails until listed, synthetic models.complete and claude -p argv caught, stale entry fails [tree ad083ce4e9ba] (2026-11-25T17:53:29Z)
- (audit adversary) `fm-reviewer pass on the audit brief; its MEDIUM and LOW findings were fixed test-first (4 red controls, then green; 17/17 green, real scan unchanged at 37 sites)` → reviewer MEDIUM fixed: models.py argv now scanned (EXCLUDED removed), process calls matched by name on any base with from-import aliases, _OPENER/_LOCAL_OPENER .open kept; gemini --prompt added. Open, documented, not fixed: functools.partial(_post, ...) as a bare reference and same-name function keys within one file were leads, not verified [tree ad083ce4e9ba] (2026-11-25T17:53:29Z)
- (audit self) `fm-reviewer pass on the audit brief; its MEDIUM and LOW findings were fixed test-first (4 red controls, then green; 17/17 green, real scan unchanged at 37 sites)` → no findings [tree ad083ce4e9ba] (2026-11-25T17:53:29Z)
## Log
- 2026-11-19T06:13:37Z created
- 2026-11-25T17:31:54Z lane: ~/.claude/foreman.lanes/T-5289 on foreman/T-5289
- 2026-11-25T17:32:04Z focused
- 2026-11-25T17:32:04Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T17:32:09Z focused
- 2026-11-25T17:45:40Z hypothesis: served_context is a models.py function that reaches the network or a process (urlopen/_LOCAL_OPENER/Popen) without sending a prompt, so NOT_SENDING needs an entry with its reason; ruled out: a scanner bug, since the call sits in models.py itself
- 2026-11-25T17:45:48Z hypothesis confirmed: served_context is a GET of /api/ps and /api/show; added to NOT_SENDING; ruled out: a scanner miss (it is in net_functions)
- 2026-11-25T17:51:08Z review pass: MEDIUM = models.py argv is not scanned (EXCLUDED) and aliased process primitives (sp.run, subprocess.call) miss the net list; LOW = _synthetic skips assertInventory, unused entries, gemini --prompt. Verifying each before editing
- 2026-11-25T17:52:03Z hypothesis: the fixes (scan models.py argv, name-based process primitives with from-import aliases, --prompt) either pass all 17 tests with the real scan unchanged, or surface real new sites or NOT_SENDING gaps in models.py to list with reasons; rules out a test-only fix
- 2026-11-25T17:54:42Z done
- 2026-11-25T17:54:48Z committed 6d0992cf4 (2 files)
- 2026-11-26T08:45:02Z lane removed: ~/.claude/foreman.lanes/T-5289 (branch foreman/T-5289 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5247 [FEATURE M, active, 2 steps] Capture-place bench: what happened to each capture scores the rule and the model, adopt writes the live or shadow row
- T-5070 [FEATURE S, active, 1 steps] Each loop-fault stop reason names a fix that has a test
- T-5288 [FEATURE M, active, 2 steps] Outside-request sink inventory
- decision 2026-11-03: [cites: user steer: read SAMPO.md (RENAME, NOW)] [check: python3 plugin/tests/run.py test_rename_scan] Rename Foreman to Sampo per SAMPO.md: aliases…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Lessons
- An allowlist scan that skips one module, or matches a call by its literal base, misses the spellings a later edit would use; pin each spelling with a control that fails first, then fix
## Files touched
- plugin/tests/test_prompt_site_inventory.py
