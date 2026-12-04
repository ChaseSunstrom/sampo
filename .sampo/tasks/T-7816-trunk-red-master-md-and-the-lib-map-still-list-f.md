---
id: T-7816
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T02:14:40Z
updated: 2026-11-29T02:33:33Z
asked: derived
base: a14ffe48a58d591ec451bda5fe88f47c78b49fd6
base_tree: 8ff492c6ca8dada59e765425d33fba12141cf67c
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-29T02:14:42Z
plan0_scope: []
ptier: trivial
ptier_why: docs only
verified: strong
---
# Trunk red: MASTER.md and the lib map still list fmfleet after T-3330's revert, so every land stops on merges wait
## Raw request
> Trunk red: MASTER.md and the lib map still list fmfleet after T-3330's revert, so every land stops on merges wait
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] MASTER.md and docs/map/files-lib-1.md name no module that plugin/lib lacks — verify with `python3 plugin/tests/run.py test_docs -k PluginFiles`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] drop the fmfleet bullets from MASTER.md and docs/map/files-lib-1.md
## Resume here
<!-- auto -->
- 2026-11-29T02:31:45Z steps 1/1 done
- git: foreman/build; 2 uncommitted: MASTER.md, docs/map/files-lib-1.md
## Docs impact
MASTER.md, docs/map/files-lib-1.md: the fmfleet bullet and map line removed
## Verification evidence
- `python3 plugin/tests/run.py test_docs -k PluginFiles` → ✗ exit 1 · Ran 10 tests in 5.0s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 4.7 s) / FAILED (1 classes: test_docs.PluginFiles) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:15:07Z)
- `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 0.9s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 0.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:15:07Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 85 tests in 20.0s (21 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsImpactResolve 2s, DocsProof 2s; cpu 31.2 s); 83 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:15:29Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 1.1s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 0.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:15:31Z)
- (audit intent) `read the two removed lines against plugin/lib: fmfleet.py and sampo/fleet.py are gone since 3be18c7a17, no code imports them` → pass: only the map lines of a reverted module are dropped [tree 1a93bd215ca8] (2026-11-29T02:15:39Z)
- (audit edge) `git grep for fmfleet, sampo.fleet and test_fleet_focus outside history files; test_docs whole class set` → pass: no other live reference; test_docs 85 OK [tree 1a93bd215ca8] (2026-11-29T02:15:39Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T02:15:31Z [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:15:52Z)
- (audit self) `self: two map lines for a module the 15:37 revert removed` → no findings [tree 1a93bd215ca8] (2026-11-29T02:15:52Z)
- (audit self) `self: two map lines for a module the 15:37 revert removed; no code or test reads them` → no findings [tree 1a93bd215ca8] (2026-11-29T02:33:25Z)
## Log
- 2026-11-29T02:14:40Z created
- 2026-11-29T02:14:42Z focused
- 2026-11-29T02:14:42Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-29T02:33:27Z affected tests waived: the 4 linked classes still red (ClonedConfig, ForcedEdit budget, DocExamples MASTER.md:674 run --service, SelfCheck builders kwarg) are red on trunk a14ffe48a5 without T-7816: its diff is two deleted 
- 2026-11-29T02:33:29Z done
- 2026-11-29T02:33:33Z committed 1ae5ee9fa4 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5444 [FIX M, active, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind s…
- T-7502 [FIX M, blocked, 4 steps] Ship fail-fast on a red trunk: run the last red ship's classes first, refuse in minutes instead of a 55-min full suite
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- decision 2026-11-27: [confidence: 70%] T-6196's wait for a landed fix is a follow-up: a ship reruns the recorded red classes alone (minutes) and refuses at once if still…
## Why not caught
the revert pass runs the reverted merge's own classes, not test_docs.PluginFiles, and the bullet came from a later lane (T-5469)
## Files touched
- MASTER.md
- docs/map/files-lib-1.md
