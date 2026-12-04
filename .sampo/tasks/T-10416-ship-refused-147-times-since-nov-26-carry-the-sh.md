---
id: T-10416
type: FIX
tier: L
status: planned
priority: normal
scope: [plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/lib/sampo/night.py, plugin/tests/test_release.py, plugin/tests/test_suite_hygiene.py]
depends_on: []
source: discovered
created: 2026-12-03T15:37:51Z
updated: 2026-12-03T15:38:12Z
asked: derived
---
# Ship refused 147 times since Nov 26: carry the ship's red set into trains and run a clean-export smoke on a timer
## Raw request
> Ship refused 147 times since Nov 26: carry the ship's red set into trains and run a clean-export smoke on a timer
## Interpretation
Reading 1 (chosen): the ship refuses because ~50 classes fail in the clean scratch tree, and the trains never run those classes, so lanes keep merging code that breaks the export; carry the refused ship's failing set into the next train as extras (plus one urgent capture) and run a periodic git-archive smoke so the set is found without a 40-minute ship. Reading 2 (ruled out): only make the ship faster or retry it, because T-7502 already runs the last red set first inside the ship and the ship still refuses 147 times; the cause is upstream of the ship, in the trains.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A refused ship's failing classes are stored as ship_red meta, run first as extras in the next train, and filed as one urgent capture — verify with `python3 plugin/tests/run.py test_release -k ShipRedCarried`
- [ ] Tests that read untracked state or a real home are linted, so the clean scratch tree stops failing classes the trains never run — verify with `python3 plugin/tests/run.py test_suite_hygiene -k CleanExport`
## Non-goals
## Approach (options → choice → why)
Option 1: store the failing set as ship_red meta in release.py on a refusal, and have train.py run it first as extras next to LIVE_SCANS (_live_extra_names, _extra_run), plus a timer-run git-archive smoke; likely outcome: the red set is seen at merge time and the ship turns green. Option 2: use-what-exists: reuse _prior_red and the ship_done ledger classes and lanes.pm_set ship_red marks (lanes.py) rather than a new store; likely outcome: least new code, and the train reads the same record the ship writes. Option 3: do-less: only lint tests that read untracked state; fails if: the other classes (LaunchSites, TiersUnchanged, Kinds, HotPathImports) fail for other reasons and the ship stays red with no early signal. Option 4: ship the last green train tip without rerunning everything; fails if: the tip is not itself clean-export green, and it hides the red set instead of fixing it. Choice 2 (70%): reuse the ship_done classes record as the ship_red source, feed it to the train extras, add the timer smoke, and lint the fixtures; it is the smallest change that makes the trains see what the ship sees.
## Risks and rollback
Risk: carried red extras lengthen each train; cap them at the ship's recorded classes within the existing extra wall. The timer smoke adds load; niced, once a day. Rollback: revert the commit; ship_red meta is ignored when absent.
## Execution prompt
## Steps
1. [ ] Red first: write test_release ShipRedCarried (ship_red stored on a refusal, passed as the next train's extras, one urgent capture) and test_suite_hygiene CleanExport (lint for tests reading untracked state or the real home); both fail today  <- CURRENT
2. [ ] Implement: release.py stores the failing set as ship_red on a refusal (from _prior_red / ship_done classes); train.py runs it first as extras via _live_extra_names and _extra_run; add a git-archive clean-export smoke on a timer unit following the night.py timer pattern
3. [ ] Fix what the lint names (fixtures under a temp home, untracked-state reads), run the targeted tests and sampo check --affected, then compare ship.log shipped count before and after
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T15:37:51Z created
## Follow-ups captured
