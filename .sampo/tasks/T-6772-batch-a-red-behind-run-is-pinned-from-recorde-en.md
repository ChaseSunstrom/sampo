---
id: T-6772
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/live-at-once.md, docs/proofs.json, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_council_e2e.py, plugin/tests/test_face_proofs.py, plugin/tests/test_first_failure_sites.py, plugin/tests/test_handover_run.py, plugin/tests/test_live_at_once.py, plugin/tests/test_pm_first_failure.py, plugin/tests/test_pm_trace_reach.py, plugin/tests/test_private_sink_inventory.py]
depends_on: [T-5005, T-5007, T-5032, T-5033, T-5035, T-5039, T-5040, T-5042, T-5046, T-5047, T-5083, T-5087, T-5089, T-5090, T-5092, T-5096, T-5097, T-5099, T-5102, T-5211, T-5212, T-5214, T-5282, T-5283, T-5290]
source: user
created: 2026-11-26T01:51:09Z
updated: 2026-12-03T05:18:18Z
asked: derived
batch: [T-5086, T-5091, T-5095, T-5103, T-5213, T-5215, T-5284, T-5292]
---
# Batch: A red behind run is pinned from recorde…; End to end: live at once, proved behind…; The post-merge verify names …
## Raw request
> T-5086: Child c6 of T-4308 (Live at once, proved behind): A red behind run is pinned from recorded reach, with no bisection
> T-5091: Child c10 of T-4308 (Live at once, proved behind): End to end: live at once, proved behind, never bricked
> T-5095: Child c2 of T-4309 (Tests cost what changed): The post-merge verify names failing tests from its first run record
> T-5103: Child c5 of T-4309 (Tests cost what changed): Every second-run site reads the first run record
> T-5213: Child c6 of T-4317 (The council): sampo run takes the hand-offs addressed to it first and reports back
> T-5215: Child c8 of T-4317 (The council): One scripted run goes through the council, the mail and a hand-off end to end
> T-5284: Child c1 of T-4331 (The face): Proof map: every README section and site page names the tests that prove it
> T-5292: Child out of T-4333 (Inventories as tests): --out targets and close lines in the private-sink inventory
## Interpretation
Reading 1: do T-5086, T-5091, T-5095, T-5103, T-5213, T-5215, T-5284, T-5292 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6772. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5086: three pending merges with recorded reach and a red HEAD run whose red class only the second reaches: the second is marked red and reverted with zero bisection runs and its revert note says it was pinned from recorded reach; a class two merges reach, or none, goes to _pm_first_red as today — verify with `python3 plugin/tests/run.py test_pm_trace_reach`
- [ ] T-5091: in a fixture project a check-green lane that breaks a test outside its reach lands live through the front gate, the behind run goes red and reverts exactly its merge, ship _verified offers no pass for the red head, and a broken library on the live tree leaves the hook answering from the green ref; the docs page names the modes, the ref and the load order the code uses — verify with `python3 plugin/tests/run.py test_live_at_once`
- [ ] T-5095: a red verify first run is stamped with a run id, and its red, flaky, inherited and reverted log lines and its postmerge record name each failing test with its first exception line from that run record, with no further run — verify with `python3 plugin/tests/run.py test_pm_first_failure`
- [ ] T-5103: a scan of release.py, lanes.py, train.py and cli.py fails when a function that runs a test command a second time (lanes.pm_rerun_cmd, release._rerun_red, a flake rerun of the same command) does not stamp its first run with a run id and read the record (core.first_failures or core.run_record) — verify with `python3 plugin/tests/run.py test_first_failure_sites`
- [ ] T-5213: a task handed to run is picked before the queue order, taken under the name run with its receipt read only once picked, and its giver hears when it is done — verify with `python3 plugin/tests/run.py test_handover_run`
- [ ] T-5215: one scripted two-model sampo code run is checked at its plan, its done and one risky step; sampo council --json then lists those three checks; a note sent to its task id is in its next turn and its receipt turns read only then; a task handed to run is picked first by sampo run's picker and its giver gets one note when it closes — verify with `python3 plugin/tests/run.py test_council_e2e`
- [ ] T-5284: every README section and every built site page has an entry in docs/proofs.json naming at least one test that exists; a missing entry, an entry for a gone section or page, or an unknown test fails naming it — verify with `python3 plugin/tests/run.py test_face_proofs`
- [ ] T-5292: the private-sink inventory counts a write to an --out target (args.out, a name bound from it, or a default joined under p.root) as bound for the repo and places the close line (the CHANGELOG write in cli._changelog_line and the commit message in cli._commit_task are seen as routed); every text --out writer is routed or reviewed with a reason, image, archive and binary writes are reviewed as no text, a synthetic unrouted --out write and a close line with its route removed are caught, and UNCLASSIFIED_MAX does not grow — verify with `python3 plugin/tests/run.py test_private_sink_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5086: pm_record stores reach; pm_run, once the flake rerun at HEAD stays red, maps each red class to the pending merges whose reach holds it before it calls _pm_first_red  <- CURRENT
2. [ ] T-5091: build the fixture from the train and post-merge test helpers with fake check commands; run the train, pm_run and the hook in order
3. [ ] T-5091: write docs/live-at-once.md: front, behind, revert, green ref, load order, switches
4. [ ] T-5095: stamp the verify full run (lanes pm_verify) and the HEAD run (_pm_green_at) with core.new_run_id, and keep core.first_failures in the postmerge record
5. [ ] T-5095: say those names in the task log lines and the postmerge_red reason; the run alone still decides a flake
6. [ ] T-5103: walk the four modules ASTs, list each rerun site with its first run, and fail naming the file, function and line of one that reads no record; a site whose command can never be tests/run.py is exempt by name with its reason
7. [ ] T-5103: a fixture module with one unstamped rerun makes the scan fail
8. [ ] T-5213: test first with a stub runner and two queued tasks, one of them handed; then prefer handed tasks in _next_runnable, take them under the name run and move the seen-run mark when one is picked
9. [ ] T-5215: one test module over the real modules with the scripted fake model and stub sessions in a temp state dir; it fails if any child's piece is left out
10. [ ] T-5284: write plugin/tests/test_face_proofs.py first, red on an empty map: read README.md ## headings and summary titles, the site keys from site/pages.py PAGES slugs (features/SLUG) plus test_site_commands.PAGE_KINDS, and resolve each proof id with ast under plugin/tests; seed a gone section, a missing page and a made-up test id to see each fail by name
11. [ ] T-5284: fill docs/proofs.json by reading each section and page against the tests that pin its claims (test_readme_claims, test_site_claims, test_recordings, test_docexamples, test_site_commands, test_face_media, test_docs, test_site, test_readme_figures, test_readme_diagrams and the per-page site tests)
12. [ ] T-5292: in test_private_sink_inventory.py treat args.out (and a name bound from it) and a default joined under p.root as repo-bound targets; review image, archive and binary writes as no text; add negative controls for an --out write and for a close line without its route
13. [ ] T-5292: run it: the outroute writers show as routed; review each other text --out writer with a reason saying why its text is no task or machine text; one that carries task text is routed in its own module with the scope widening logged; lanes.close_line changes only if the walk cannot see the route at the write
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:09Z created
## Follow-ups captured
- [ ] FEATURE: Unlanded work left in T-8329's lane after its merge: plugin/lib/sampo/serve.py (_clear_resume_why gains held= to drop resume_why from the in-memory brief; _prompt strips shell/markup chars from plan_verify commands) and plugin/tests/test_r… (f-65809c3e discovered) — whole text: audits/T-6772.finding-65809c3e.md
