---
id: T-5164
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/boardkit.py, plugin/lib/fmboardkit.py, plugin/lib/sampo/boardspecs/__init__.py, plugin/lib/sampo/panelfeed.py, MASTER.md, docs/map/files-lib-6.md, plugin/tests/test_boardkit.py]
depends_on: [T-5156, T-5263]
source: user
created: 2026-11-19T06:11:24Z
updated: 2026-11-30T05:23:35Z
parent: T-4328
big_key: kitpart
big_sig: 2d1ab724
harness_plan: big
batched_in: T-6780
---
# Board panel entries and pictures from the panel kit
## Raw request
> Child kitpart of T-4328 (The live page and the Board): Board panel entries and pictures from the panel kit
## Interpretation
T-4328's Design, the interfaces this child touches:
- note: review 2026-11-18: the panel kit milestone T-4327 (which this one depends on) already maps the Board nine (its child k6: lanes, train, cpu, loop, library, models, sampo, state, tests) and Sessions, Asks, Ship and CI, Usage, Guard and the big-task tree (its child k7) to kit panels in plugin/lib/sampo/panelfeed.py, and says m2 mounts panelfeed.spec, never a copy; so this plan writes no specs of its own for those panels and takes the kinds T-4327 chose (the machine, flow and people children and the Lanes and Merge train half of work were dropped as duplicates of T-4327 k6 and k7)
- interface: plugin/lib/sampo/boardkit.py: panels(snapshot, ctx=None, hidden=()) is the ordered list [{key, n, kind, title, what, accent, stat, foot, hash, span, view}]: one entry per panelfeed panel, keyed by the part it maps (lanes, train, cpu, loop, library, models, sampo, state, tests, sessions, asks, ship, usage, guard, bigs), then one per boardspecs panel, in board layout order when T-3739 is in; the key stays outside the kit panel (kit panels refuse extra fields: panelkit.py:196); a spec that raises or fails check_data gives the kit reason picture for that panel, logged, never a 500; it is the one entry list: the mod view.kit of T-4329 (its modkit child) reads it, never a copy
## Assumptions (confidence)
## Acceptance criteria
- [ ] boardkit.panels gives one entry per panelfeed panel keyed by its part and one per boardspecs panel, in order, each with a hash that changes only with its data; svg draws every entry kind body in dark and light; a raising or invalid spec gives only that panel its reason picture; a boardspecs key the feed already maps is refused; panels on an oversized snapshot stays under 50 ms; the kit feed tests stay green — verify with `python3 plugin/tests/run.py test_boardkit test_panel_feed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in plugin/tests/test_boardkit.py over empty, typical and oversized fixture snapshots and a raising stub spec  <- CURRENT
2. [ ] boardkit.py with panels, svg, project_accent and the bounded cache; the boardspecs package with pkgutil discovery; panelfeed gains parts(snapshot), the (part, panel) pairs its spec() is made of, if it has none, so the key stays outside the kit panel
3. [ ] the fmboardkit shim, its MASTER bullet and its docs/map/files-lib-6.md line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:24Z created
- 2026-11-19T06:18:51Z set depends_on=['T-5156', 'T-5263']
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
- [ ] FIX: A live train checks the merged tree's MASTER.md names every module (doctor.missing_modules) per lane and parks the lane that adds an unnamed one, instead of landing it and refusing every later close on self docs (2026-11-21: T-3330's sampo… (f-8d4d9c80 discovered) — whole text: audits/T-5164.finding-8d4d9c80.md
- [ ] FIX: - The union merge on MASTER.md can silently keep a stale bullet and drop the newer one, as happened with fmkalevala. A test that every MASTER bullet's module has a shard entry, or a lint for duplicat… (f-7580b1ef discovered)
- [ ] CLEAN: After T-5774 lands: dedupe the MASTER.md index lines and shard entries both T-5845 and T-5774 moved (fmtargets, fmpilotsig, fmpulse, fmdeadfeatures, fmkeeper; three ops-1 entries in ops-4 and ops-5); keep one entry each (f-04bd09b0 discovered)
- [ ] FEATURE: The land writes a lane's MASTER.md skill mention (union-merged like T-5445), so 'self docs: MASTER.md doesn't mention the skill' never leaves a hand close (descoped from T-7329 AC2) (f-4bf5c16c discovered)
- [ ] FEATURE: FEATURE: T-3891 remainder (from T-6694): the exam corpus (exam.jsonl with at least 6 languages and 9 scenarios per kind, hidden answer keys, held-out third sealed via genledger.seal), a fm genesis draft CLI for an empty folder plus 'make t… (f-d1a4d9d7 followup) — whole text: audits/T-5164.finding-d1a4d9d7.md
- [ ] FEATURE: FEATURE: T-3898 Anticipation exam (from T-6694, untouched): exam kinds steer, ahead, machine, carry, forecast, breakage with child-authored scenarios, graded by consequence and lead time against persistence and churn x FIX-history baseline… (f-378fed22 followup) — whole text: audits/T-5164.finding-378fed22.md
