---
id: T-8470
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:38:01Z
updated: 2026-12-03T18:41:07Z
asked: derived
---
# Sampo lane land --merged holds the land for up to 50 minutes: it waits up to 1800 s for…
## Raw request
> PERF: sampo lane land --merged holds the land for up to 50 minutes: it waits up to 1800 s for the post-merge verify of the lanes, then runs its own full sampo check for the same trunk ('no gate pass on record for the trunk: one sampo check for the 11 lane(s)', 17:14-17:40 2026-11-29) while 30 accepted lanes wait; it should reuse the post-merge verify records of that trunk as its gate pass and not hold the train lock while it waits
## Interpretation
Reading 1 (chosen): `sampo lane land --merged` (train.land_merged) finds no check_run row for the trunk's code tree after it waited for the post-merge verify (a hand-merged lane has none; the verify's green lives in postmerge/<sha>.json and .full.json, which cli._full_pass never reads), so it runs its own full `sampo check` (the whole suite plus the other gates) under the land lock, 17:14-17:40 on 2026-11-29, while accepted lanes wait. Done means: when a green post-merge verify record proves the trunk's code tree (cli._pm_green_rec, a full non-partial non-narrowed record) the sweep reuses it as the suite gate's pass and runs only the gates that verify did not cover, once, and each close then reuses that pass. Reading 2 (ruled out): the 1800 s wait holds the land lock. Ruled out because _wait_pm already runs before the lock is taken (T-5368, test_merged_waits_for_the_verify_with_no_land_lock_held proves it); what still holds the lock is the duplicate check after the wait. Reading 3 (ruled out): lower PM_WAIT_S. Ruled out because a shorter wait only makes the sweep close beside a running verify and rerun its tests, which is the waste being removed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a green post-merge verify record for the trunk's code tree means land --merged runs no whole-suite gate and still runs the other configured gates once, and every close reuses that pass (gate_runs for the suite gate is 0) — verify with `python3 plugin/tests/run.py test_land_merged`
- [ ] with no green record, or a partial, narrowed or red one, land --merged still runs one full sampo check as before (existing tests stay green) — verify with `python3 plugin/tests/run.py test_land_merged test_lane_land`
- [ ] the pass the sweep records is read by cli._cached_pass only for the code tree the verify proved (a record for older code never serves) — verify with `python3 plugin/tests/run.py test_land_merged test_close_affected`
## Non-goals
## Approach (options → choice → why)
Option 1: in land_merged, after _full_pass misses, ask cli._pm_green_rec(p, code_tree(HEAD)) and, on a hit, run `sampo check` with the suite gate (the configured run.py command) marked covered by that record so only the cheap gates run, then record the check_run row (with a post-merge note) so each close's _full_pass hits; likely outcome: the sweep's check drops from the full suite (~20+ min) to the cheap gates (a minute or two), the 26-minute hold goes, and one pass still serves every close. Option 2: use-what-exists: only add `elif cli._pm_green_here(p, ctree)` to land_merged and skip the check entirely; likely outcome: tiny diff, but the configured gates other than the suite (doctor, roundtrip, bench, mods test, replay, workflowlint) are never run on the trunk and each close's finish still runs its own full check because _cached_pass sees no row, so it saves nothing and loosens the gate. Option 3: do-less: shorten PM_WAIT_S or run the check before the lock; fails if the lock is dropped before the check (the trunk could move under it) or if the verify is still running (the suite is rerun anyway, the very cost we want gone). Option 4: write a synthetic check_run ledger row from the pm record; fails if the row claims gates that never ran (a false pass the close trusts). Choice 1 (70%): the pm record proves exactly the suite gate on exactly this code tree, so reuse that and run the rest; the gate stays whole and the two-step cost disappears.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_land_merged.py: a hand-merged trunk with a green postmerge record (pm_file state green, same code tree) must run no suite gate and one pass of the other gates, and a partial, narrowed, red or older-code record must still run the full check  <- CURRENT
2. [ ] In plugin/lib/sampo/train.py land_merged (and its helpers, with cli._pm_green_rec as the proof): when _full_pass misses and a full green record covers the trunk's code tree, run the check with the suite gate satisfied by that record, record the check_run row so each close's _full_pass reuses it, and say 'reused the post-merge verify's green record for the trunk's code tree' in the gate line
3. [ ] Keep the lock rules: the wait stays before the land lock (T-5368), the reuse decision and the check stay under it; handle a verify that ends red while the sweep waited (no reuse, the old full check path)
4. [ ] Run test_land_merged, test_lane_land and test_close_affected; add the numbers (check seconds before and after on a fixture) and a CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_land_merged test_lane_land` → ✗ exit 124 · not run class: test_lane_land.FreshProcess / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T18:41:07Z)
## Log
- 2026-11-29T23:38:01Z created
## Follow-ups captured
