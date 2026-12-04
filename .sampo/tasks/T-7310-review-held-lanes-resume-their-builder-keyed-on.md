---
id: T-7310
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T10:49:00Z
updated: 2026-12-02T01:00:10Z
asked: derived
batched_in: T-8408
---
# Review-held lanes resume their builder: keyed on changes_asked, own budget, uncommitted work taken in
## Raw request
> Review-held lanes resume their builder: keyed on changes_asked, own budget, uncommitted work taken in
## Interpretation
Reading 1 (chosen): 46 lanes sit held 'the lane pilot asked for changes' for days because resume_cause matches only the text 'waiting for the builder's next commit' and refuses any lane with uncommitted work, while the pilot's fix round refuses lanes with uncommitted work: a deadlock; and RECOVERIES_MAX=2 is shared, so a lane resumed twice for run_unfinished is blocked at its first review ask (13 of 46 are blocked). Reading 2 (ruled out): raise RECOVERIES_MAX; it keeps the text match and the deadlock.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lanes.resume_cause gives a why for a lane whose meta changes_asked == 'lane-pilot' at its current tree, whatever pilot_reason says (after 1 fix round / with no fix round run / waiting for the builder's next commit) — verify with `python3 plugin/tests/run.py test_lanes -k ResumeCause`
- [ ] a returned builder (no live process) that left uncommitted work in a changes_asked lane is resumed (its session commits or drops the work) instead of skipped forever — verify with `python3 plugin/tests/run.py test_lanes -k ResumeCause`
- [ ] a review resume counts toward its own cap (REVIEW_RESUMES_MAX, meta review_resumes), not RECOVERIES_MAX: a lane resumed twice for run_unfinished still gets its review resumes — verify with `python3 plugin/tests/run.py test_serve -k KeptLanes`
## Non-goals
## Approach (options → choice → why)
1) key on meta + own review budget + resume dirty lanes whose builder is gone; outcome: every held lane gets its builder back with the findings. 2) use what exists: the lead-driven sweep (CHANGES_ASKED_SWEEP_S, stopped()); fails if: no lead runs it overnight. 3) do less: widen the text match; fails if: the next wording change strands lanes again. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test_lanes ResumeCause: red tests for the three pilot_reason wordings and for uncommitted work with a returned builder  <- CURRENT
2. [ ] lanes.resume_cause: read meta changes_asked/changes_asked_tree (the land's hold reason), not the reason text; uncommitted work blocks only while the builder runs
3. [ ] serve._kept_lanes/_mark_resume/_block_capped: a review resume is counted in review_resumes with its own cap; test_serve KeptLanes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:49:00Z created
- 2026-11-28T03:47:51Z set priority=urgent
- 2026-11-29T23:27:41Z batched into T-8408
## Follow-ups captured
- [ ] FEATURE: test_serve.py UnlandedBlocked's docstring says it "merges trunk first when it is recovered"; I did not check that the code does this. Also, SPEED_HOOK's `guard[a-z_]*\.py` matches guardrails.py, so a… (f-b101f2a8 discovered)
- [ ] FIX: FIX: the pool's start-time _kept_lanes scan runs before its try/except (serve.py _run_pool): a LockTimeout there skips the stop, so sessions already started or adopted run unwatched and shutdown(wait=True) blocks on them. DONE-WHEN: the sc… (f-70f7f7ef discovered) — whole text: audits/T-7310.finding-70f7f7ef.md
- [ ] FIX: test_serve.StartInLane is red on trunk (foreman/build a14ffe48a5) before any lane change; every lane touching serve.py inherits the red (seen in T-7797's full test_serve run) (f-78ebfe6e discovered)
- [ ] FIX: FIX: serve._resume_model's cli.mutate has no LockTimeout handling, so a busy project lock raises out of _kept_lanes each pass (serve.py ~1528; T-7797 pass 4 review, LOW) (f-c462a26a discovered)
- [ ] FIX: serve.py _Adopted.kill and _stop killpg a recorded pid with no start-tick check (serve.py ~1843, ~2328), so a reused pid's group can be killed. Lead, unverified: T-7922 audit (adversary). Check and reproduce first (f-5ca7132c discovered)
- [ ] FIX: serve.py _remove_run_units (~498) removes a systemd FragmentPath without the _run_unit_ours check that run_service_off makes. Pre-existing, found by T-7922 audit (f-6c291add discovered)
- [ ] FIX: T-7422 close preflight writes one Log line and does not hold the close; reviewer read the brief's NEVER rule as requiring a hold (serve.py _close_preflight). Confirm the criterion and make the preflight a hold or record it (f-f053043b discovered)
- [ ] FIX: FIX: five plugin/tests/test_lanes.py tests are red on trunk 809a96a9dc (LaneRecovery next in full autonomy, BriefOversizeRefused no-file, BaseTree and TaskBase trunk-merged lane base counting trunk's files); found by T-4349's verify run (f-6747e115 discovered)
- [ ] FIX: FIX: test_lanes BriefOversizeRefused (a refused sampo lane brief leaves a stale brief file) and AffectedFirstRunnerToken (fixture lacks the tests dir) are red in the full test_lanes module; not caused by T-8323, which changes only test_lan… (f-c0bb3c51 discovered) — whole text: audits/T-7310.finding-c0bb3c51.md
- [ ] FIX: Foresight scan flags in-window literal dates in tests: plugin/tests/test_lanes.py:5286 (2026-12-01) and plugin/tests/test_site.py:475,478 (2026-12-07..09); same class as T-6711, which fixed only its six (f-ffe27c36 discovered)
- [ ] FIX: a close's preflight gaps go only to the brief Log and never reach the builder as a note (serve.py ~2287; NEVER rule) (f-bb57580d discovered)
