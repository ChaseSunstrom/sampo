---
id: T-5099
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_full_pass_shared.py]
depends_on: [T-5095, T-5096, T-5046]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-30T21:29:14Z
parent: T-4309
big_key: a2
big_sig: 18367933
harness_plan: big
batched_in: T-6774
---
# One tree runs the uncached full suite once
## Raw request
> Child a2 of T-4309 (Tests cost what changed): One tree runs the uncached full suite once
## Interpretation
T-4309's Design, the interfaces this child touches:
- interface: a site that may run tests again stamps its first run with core.new_run_id(cmd) and passes run_id to core.run_command; test_first_failure_sites (c5) holds every call of lanes.pm_rerun_cmd, release._rerun_red and each flake rerun of the same command in release.py, lanes.py, train.py and cli.py to that
- note: risk: T-4308 (Live at once) plans the verify behind and its revert in plugin/lib/sampo/lanes.py and a checks field on pm_full_pass rows (its c5); c2 and a2 touch only the verify naming and its pass lookup there. T-4312 may plan the parser built per verb for CPU; b1 changes only what the recorder keys, not how the parser is built.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a ship clean uncached full run is kept by its tree through lanes.pm_full_pass; the post-merge verify of a merge whose tree has that pass in this environment records green from it with no suite run and counts it as its uncached run; a later ship of the same tree takes it too — verify with `python3 plugin/tests/run.py test_full_pass_shared`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] release.ship records its own full pass (tree, cmd, env, and the checks it ran once T-4308 gives rows a checks field) with lanes.pm_full_pass after a clean run  <- CURRENT
2. [ ] pm_verify and _pm_green_at look up lanes.pm_full_passes for the tree first and say whose pass they took
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:04Z set depends_on=['T-5095', 'T-5096', 'T-5046']
- 2026-11-26T01:51:10Z batched into T-6774
## Follow-ups captured
- [ ] PERFORMANCE: PERF: sampo check --affected counts files other merges changed on trunk since the task's start as the task's own: on 2026-11-21 T-5386 (7 files: models.py, louhi.py, 3 tests, a map page, CHANGELOG) got 2305 test classes, hubs from cli.py, … (f-091d4b13 discovered) — whole text: audits/T-5099.finding-091d4b13.md
- [ ] PERFORMANCE: a post-merge verify whose known-red rerun fails holds sha pending with no full run and no clearing path until trunk's reds go green; tell trunk's red from sha's (or run the rerun on trunk's tree) so a fix on trunk can clear the hold (from … (f-9ff450d3 discovered) — whole text: audits/T-5099.finding-9ff450d3.md
- [ ] PERFORMANCE: review_hold runs two uncached git diff calls per lane on the serve path (serve.py ~2571, lanes.py ~3909); memoize or measure them (f-d8d82792 discovered)
- [ ] PERFORMANCE: a failing checklist pass retries hourly; worst case ~24 Haiku calls a day per project (~240k input tokens); back off to daily after N consecutive failures (lanes.py CHECKLIST_RETRY_S) (f-1f6200dd discovered)
- [ ] PERFORMANCE: the post-merge reruns at lanes.py _pm_cmd_green_at/_pm_first_red and the probe's own run use uncapped c.load_scaled (load 40: 10 h per rerun) while a claim blocks newer merges; cap them like _pm_known_rerun (T-6831 review, pre-existing) (f-8c59b4b0 discovered)
- [ ] PERFORMANCE: split lanes.py (13,018 lines) and cli.py (14,506 lines) into modules by area, with the old import paths kept, once the open lanes on them drain. These two files are the hottest shared files: most lanes touch one, so lanes share them under … (f-a1b4e8ae discovered) — whole text: audits/T-5099.finding-a1b4e8ae.md
