---
id: T-5288
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_outward_sink_inventory.py, plugin/lib/sampo/pr.py, plugin/lib/sampo/eco.py, plugin/tests/test_private_terms.py]
depends_on: []
source: user
created: 2026-11-19T06:13:37Z
updated: 2026-11-25T19:15:29Z
parent: T-4333
big_key: outward
big_sig: f22fe409
harness_plan: big
builder_model: haiku
base: 50a0ae3baa964f3d078d2d2155022f07ba715c98
base_tree: 6440e8134e77e33f380f54ee96de6fea9714cd2f
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T17:31:41Z
plan0_scope: [plugin/tests/test_outward_sink_inventory.py, plugin/lib/sampo/pr.py]
review_tree: 3ff8d78cfa30
changes_asked: a1d021b885a79b611
changes_asked_at: 2026-11-25T18:20:48Z
changes_asked_tree: 0a05248a8a5b
recoveries: [run_unfinished@2026-11-25T18:31:32Z, run_unfinished@2026-11-25T18:33:36Z]
ptier: normal
ptier_why: claimed M; 4 files; 527 changed lines; no linked test for plugin/lib/sampo/eco.py, plugin/lib/sampo/pr.py
verified: strong
builder_returned: 2026-11-25T18:58:25Z
reviewed_tip: b15073d307962f16ae759a575259eed6c067534c
accepted_tip: b15073d307962f16ae759a575259eed6c067534c
accepted_at: 1795633211.5
pilot_outcome: accepted
lane_stop: merged 2026-11-25T19:15:24Z
---
# Outside-request sink inventory
## Raw request
> Child outward of T-4333 (Inventories as tests): Outside-request sink inventory
## Interpretation
T-4333's Design, the interfaces this child touches:
- none names its files: read T-4333's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] a test walks plugin/lib with ast and finds every outside request carrying text (a urllib Request or urlopen with data or a query built from a value, a gh or glab write subcommand run directly or through a wrapper such as ci._gh or eco._gh, a Jira or Linear post through eco._tracker) and fails for one neither routed through redact_local nor reviewed with a reason; pr.post sends its body through c.redact_local strictly; a synthetic unrouted POST, a synthetic gh issue create through a wrapper and a stale entry each fail — verify with `python3 plugin/tests/run.py test_outward_sink_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/tests/test_lane_train.py.
## Execution prompt
## Steps
1. [x] write plugin/tests/test_outward_sink_inventory.py: its own AST walk (import aliases, a name assigned from a call) over urllib Request and urlopen with data or a built query; a function whose argv is gh or glab followed by its parameters is a wrapper, and each caller that passes a write subcommand (issue or pr comment or create, api with -f or -F, release create) is a sink; eco._tracker posts; the models.py transport requests are reviewed as the model prompt class that test_prompt_site_inventory lists; REVIEWED keyed (file, function) with a reason
2. [x] run it and classify each site (fixed text, model transport, routed); pr.post routes body through c.redact_local strictly before the publish grant is spent (an unreadable list refuses the post), with a test in the module; any other real unrouted sink is routed in its own module with the scope widening logged
## Resume here
<!-- auto -->
- 2026-11-25T18:24:44Z step 2/2: run it and classify each site (fixed text, model transport, routed); pr.post routes body through c.redact_local strictly before the publish grant is spent (an unreadable list refuses the post), with a test in the module; any other real unrouted sink is routed in its own module with the scope widening logged
- git: foreman/T-5288; 3 uncommitted: plugin/lib/sampo/eco.py, plugin/lib/sampo/pr.py, plugin/tests/test_outward_sink_inventory.py
- touched since last checkpoint: plugin/tests/test_outward_sink_inventory.py
- ruled out: the earlier fixpoint leak (fixed by one-hop).
- failures met: " 0>&0 | cut -c0-0
## Docs impact
none: test-only inventory and redaction on posts; no user-facing docs changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_outward_sink_inventory` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 10 more green in the cache / OK [ran] [tree 0a05248a8a5b] [world c30dcdb9a4] (2026-11-25T18:16:52Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_outward_sink_inventory` → exit 0 · Ran 10 tests in 28.6s (9 jobs, 16 at a time; slowest: OutwardSinkInventory.test_a_reviewed_entry_is_still_an_unrouted_sink 26s, OutwardSinkInventory.test_each_entry_names_a_kind_and_a_reason 25s, OutwardSinkInventory.test_every_outward_sink_is_routed_or_reviewed 25s; cpu 75.7 s; waited 20 s of 29 s wall for a slot (71%), 80 s summed over jobs) / OK [ran] [tree 0a05248a8a5b] [world c30dcdb9a4] (2026-11-25T18:17:25Z)
- (ac 1) `python3 plugin/tests/run.py test_outward_sink_inventory 2>&1 | head -150` → exit 0 · Ran 18 tests in 51.7s (17 jobs, 16 at a time; slowest: OutwardSinkInventory.test_each_entry_names_a_kind_and_a_reason 28s, OutwardSinkInventory.test_every_outward_sink_is_routed_or_reviewed 28s, OutwardSinkInventory.test_a_reviewed_entry_is_still_an_unrouted_sink 28s; cpu 97.3 s) / OK [ran] [tree 49d613ec2c0c] [world c30dcdb9a4] (2026-11-25T18:34:44Z)
- (step 2) `python3 plugin/tests/run.py test_outward_sink_inventory 2>&1 | head -150` → exit 0 · Ran 18 tests in 51.7s (17 jobs, 16 at a time; slowest: OutwardSinkInventory.test_each_entry_names_a_kind_and_a_reason 28s, OutwardSinkInventory.test_every_outward_sink_is_routed_or_reviewed 28s, OutwardSinkInventory.test_a_reviewed_entry_is_still_an_unrouted_sink 28s; cpu 97.3 s) / OK [ran] [tree 49d613ec2c0c] [world c30dcdb9a4] (2026-11-25T18:34:44Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-5288 && FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_outward_sink_inventory test_private_terms 2>&1 | tail -8` → exit 0 · Ran 40 tests in 113.0s (35 jobs, 16 at a time; slowest: OutwardSinkInventory.test_a_reviewed_entry_is_still_an_unrouted_sink 29s, OutwardSinkInventory.test_each_entry_names_a_kind_and_a_reason 26s, OutwardSinkInventory.test_every_outward_sink_is_routed_or_reviewed 26s; cpu 89.1 s; waited 111 s of 113 s wall for a slot (99%), 688 s summed over jobs) / OK [ran] [tree 232c13bf01cd] [world c30dcdb9a4] (2026-11-25T18:54:20Z)
- (step 2) `python3 plugin/tests/run.py test_outward_sink_inventory` → exit 0 · Ran 20 tests in 71.7s (19 jobs, 16 at a time; slowest: OutwardSinkInventory.test_each_entry_names_a_kind_and_a_reason 35s, OutwardSinkInventory.test_a_reviewed_entry_is_still_an_unrouted_sink 29s, OutwardSinkInventory.test_every_outward_sink_is_routed_or_reviewed 29s; cpu 98.8 s; waited 26 s of 72 s wall for a slot (36%), 305 s summed over jobs) / OK [ran] [tree 232c13bf01cd] [world c30dcdb9a4] (2026-11-25T18:55:35Z)
- (step 1) `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 15.3 s); 19 more green in the cache / OK [ran] [tree 232c13bf01cd] [world c30dcdb9a4] (2026-11-25T18:55:53Z)
- (ac 1) `python3 plugin/tests/run.py test_outward_sink_inventory` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T18:55:35Z [ran] [tree 232c13bf01cd] [world c30dcdb9a4] (2026-11-25T18:56:17Z)
- (audit adversary) `reviewer's adversary hole fixed (a sink added to a reviewed function was exempt): reviewed entries now list their sink labels incl. gh flags; new tests for a new sink and an added flag; pr.post and eco._post redact strictly; test_private_terms classifies eco.py, pr.py, friction.py as strict` → reviewed exemption per function → fixed by label-keyed entries, tested [tree 232c13bf01cd] (2026-11-25T18:56:17Z)
- (audit intent) `reviewer's adversary hole fixed (a sink added to a reviewed function was exempt): reviewed entries now list their sink labels incl. gh flags; new tests for a new sink and an added flag; pr.post and eco._post redact strictly; test_private_terms classifies eco.py, pr.py, friction.py as strict` → strict ticket-post refusal on unreadable list → decided and recorded (sampo decide) [tree 232c13bf01cd] (2026-11-25T18:56:17Z)
- (audit adversary) `reviewer's adversary hole fixed (a sink added to a reviewed function was exempt): reviewed entries now list their sink labels incl. gh flags; new tests for a new sink and an added flag; pr.post and eco._post redact strictly; test_private_terms classifies eco.py, pr.py, friction.py as strict` → reviewed exemption per function → fixed by label-keyed entries, tested [tree 232c13bf01cd] (2026-11-25T18:56:45Z)
- (audit intent) `reviewer's adversary hole fixed (a sink added to a reviewed function was exempt): reviewed entries now list their sink labels incl. gh flags; new tests for a new sink and an added flag; pr.post and eco._post redact strictly; test_private_terms classifies eco.py, pr.py, friction.py as strict` → strict ticket-post refusal on unreadable list → decided and recorded (sampo decide) [tree 232c13bf01cd] (2026-11-25T18:56:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3ff8d78cfa30] (2026-11-25T19:00:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3ff8d78cfa30] (2026-11-25T19:00:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3ff8d78cfa30] (2026-11-25T19:00:08Z)
## Log
- 2026-11-19T06:13:37Z created
- 2026-11-25T17:31:30Z lane: ~/.claude/foreman.lanes/T-5288 on foreman/T-5288
- 2026-11-25T17:31:41Z focused
- 2026-11-25T17:31:41Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T17:31:46Z focused
- 2026-11-25T17:39:10Z set scope=['plugin/tests/test_outward_sink_inventory.py', 'plugin/lib/sampo/pr.py', 'plugin/lib/sampo/eco.py']
- 2026-11-25T17:39:11Z scope widened to plugin/lib/sampo/eco.py: eco._post posts a comment body (GitHub, Jira, Linear) unredacted; now redacted strictly on entry, a one-line change, so it routes through redact_local like pr.post (T-5288 sink inventory)
- 2026-11-25T17:52:13Z hypothesis: the 2 open sites (ci._poll -> ci._latest, scout.context -> unrelated scout._latest) are name-only matches and forwarder callers; fix = resolve calls through the file's own defs/imports, judge by-name argv only at seed wrappers (_gh). Ruled out: the earlier fixpoint leak (fixed by one-hop).
- 2026-11-25T18:22:27Z hypothesis: the reviewer's four holes (flag glue, gh-word position, attribute wrappers, branch-dependent redaction) are fixed in the walk; run the synthetic tests and the live-tree audit to see what the fixes open
- 2026-11-25T18:27:48Z hypothesis: eco._post and pr.post are open only because the project handle p and the tracker svc/key are sent as raw parameters; counting only each sink's text arguments should clear them without weakening the raw-parameter rule
- 2026-11-25T18:38:26Z set scope=['plugin/tests/test_outward_sink_inventory.py', 'plugin/lib/sampo/pr.py', 'plugin/lib/sampo/eco.py', 'plugin/tests/test_private_terms.py']
- 2026-11-25T18:38:27Z scope widened to plugin/tests/test_private_terms.py: the STRICT inventory must classify the two readers this diff adds (eco.py, pr.py) and friction.py, which was already a reader and failed on HEAD
- 2026-11-25T18:56:50Z affected tests waived: affected set is 61 test files, ~2870 s on 2 workers (over the 1500 s close limit); the lane's sampo run merge runs the full gate; the directly covering suites (test_outward_sink_inventory 20, test_pri
- 2026-11-25T18:56:55Z done
- 2026-11-25T18:57:03Z committed b15073d30 (5 files)
- 2026-11-25T18:58:25Z fm run: its session returned; the lane pilot reviews it
- 2026-11-25T19:15:24Z merged foreman/T-5288 in merge train
- 2026-11-25T19:15:29Z lane removed: ~/.claude/foreman.lanes/T-5288
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5070 [FEATURE S, active, 1 steps] Each loop-fault stop reason names a fix that has a test
- T-5247 [FEATURE M, active, 2 steps] Capture-place bench: what happened to each capture scores the rule and the model, adopt writes the live or shadow row
- T-5292 [FEATURE M, planned, 2 steps] --out targets and close lines in the private-sink inventory
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/pr.py; re-ground the plan against them before editing
## Lessons
- a reviewed exemption must pin what it reviewed (its sink labels), not the whole function; a lease held by a session no longer live blocks edits until it expires
## Files touched
- plugin/tests/test_outward_sink_inventory.py
- plugin/lib/sampo/pr.py
- plugin/lib/sampo/eco.py
- plugin/tests/test_private_terms.py
