---
id: T-6832
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_finished_lanes_batch.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:42Z
updated: 2026-11-28T15:54:06Z
asked: derived
batch: [T-5971, T-6329]
plan_verify: [python3 -m pytest plugin/tests/test_lanes.py -q, python3 -m pytest plugin/tests/test_finished_lanes_batch.py -q]
base: 334865a07e624bec82fb3b9375f0f84c31afbd14
base_tree: c209ea2448c9e8b5e221352135112a1c54ac5aa7
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-28T14:28:19Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_finished_lanes_batch.py]
builder_model: haiku
review_tree: 3947cb67dd4f
changes_asked: abe7b716d5fcab0d7
changes_asked_at: 2026-11-28T14:41:24Z
changes_asked_tree: b7853c5c0fef
ptier: normal
ptier_why: claimed M; 5 files; 180 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/redfirst.py
verified: strong
unproven: [meaning, perf-typed]
builder_returned: 2026-11-28T14:51:40Z
returned_tip: dc908e26badfd11d3c7218b01a15e21fbc806457
pilot_for: 2026-11-28T14:51:40Z
reviewed_tip: dc908e26badfd11d3c7218b01a15e21fbc806457
accepted_tip: dc908e26badfd11d3c7218b01a15e21fbc806457
accepted_at: 1795880132.4
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T14:51:40Z
pilot_done_tip: dc908e26badfd11d3c7218b01a15e21fbc806457
pilot_done_at: 2026-11-28T15:35:33Z
lane_stop: merged 2026-11-28T15:54:03Z
---
# Batch: T-5964 follow-up: cap past findings and…; lanes.py git archive reads (around 2761…
## Raw request
> T-5971: T-5964 follow-up: cap past findings and past nits in the review brief by size with a long-history BriefSize fixture; try/except around the touched-file unlink; refuse non T-NNNN ids before joining paths; drop a stale review.md when a payload write fails
> T-6329: lanes.py git archive reads (around 2761 and 6426) have no size cap: stream with a cap and kill git past it
## Interpretation
Reading 1: do T-5971, T-6329 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6832. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5971: T-5964 follow-up: cap past findings and past nits in the review brief by size with a… works
- [x] T-6329: a git archive past the cap is cut and git killed, never read whole — verify with `python3 plugin/tests/run.py test_lanes -k ArchiveCapped`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-5971: T-5964 follow-up: cap past findings and past nits in the review brief by size with a…
2. [x] T-6329: test-first: ArchiveCapped red on trunk
3. [x] T-6329: reuse redfirst._archive's capped stream for both call sites
## Resume here
<!-- auto -->
- 2026-11-28T14:39:47Z steps 3/3 done
- git: foreman/T-6832; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/redfirst.py, plugin/tests/test_audit.py, plugin/tests/test_lanes.py
- ruled out: a long history of long nits still blows the 8000-char brief), lowering the REAL nits floors (rejected: weakens the regression guard).
## Docs impact
none: internal review-brief caps, no user-facing docs change
## Verification evidence
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped` → ✗ exit 1 · Ran 3 tests in 0.058s / FAILED (errors=3) [ran] [tree 753571e3a524] [world c30dcdb9a4] (2026-11-28T14:30:49Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped` → exit 0 · Ran 3 tests in 0.072s / OK [ran] [tree ad30b1559d25] [world c30dcdb9a4] (2026-11-28T14:31:21Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_audit.BriefSize test_audit.BriefSizeReal` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1956456-lykgpwap/.runlock' mode='w' encoding='UTF-8'> [ran] [tree b7853c5c0fef] [world c30dcdb9a4] (2026-11-28T14:36:53Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped` → exit 0 · Ran 3 tests in 0.090s / OK [ran] [tree b7853c5c0fef] [world c30dcdb9a4] (2026-11-28T14:37:24Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_audit.BriefSize test_audit.BriefSizeReal` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2456638-1yf59obk/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 7f7d6c312770] [world c30dcdb9a4] (2026-11-28T14:49:49Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped` → exit 0 · Ran 3 tests in 0.064s / OK [ran] [tree 7f7d6c312770] [world c30dcdb9a4] (2026-11-28T14:49:49Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped` → exit 0 · Ran 3 tests in 0.064s / OK [ran] [tree 7f7d6c312770] [world c30dcdb9a4] (2026-11-28T14:49:50Z)
- (audit intent) `fm-reviewer pass; test bound tightened, cap now binds in the fixture` → 1 finding fixed test-first, 1 captured as T-7704 [tree 7f7d6c312770] (2026-11-28T14:50:07Z)
- (audit adversary) `fm-reviewer pass; proc.kill on the Popen the stub returns, pth only from written under p.dir/audits` → no destructive sink reached; no findings [tree 7f7d6c312770] (2026-11-28T14:50:07Z)
- (audit edge) `fm-reviewer pass; _shape_run moved outside the archive except` → fixed; the whole-archive buffer captured as T-7704 [tree 7f7d6c312770] (2026-11-28T14:50:08Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped test_finished_lanes_batch` → exit 0 · Ran 11 tests in 1.192s / OK [ran] [tree 7f7d6c312770] [world c30dcdb9a4] (2026-11-28T14:50:27Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ArchiveCapped` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: ArchiveCapped 0s; cpu 3.5 s) / OK [ran] [tree 7f7d6c312770] [world c30dcdb9a4] (2026-11-28T14:50:27Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge): two findings fixed test-first, one captured (T-7704). test_audit BriefSize+BriefSizeReal 14/14 OK; test_lanes 883 run with 6 failures identical on base 334865a07e (pre-existing, logged); test_finished_lanes_batch 8/8 OK; ArchiveCapped 3/3 OK` → test bound now distinguishes the cap (fixed) [tree 7f7d6c312770] (2026-11-28T14:50:27Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge): two findings fixed test-first, one captured (T-7704). test_audit BriefSize+BriefSizeReal 14/14 OK; test_lanes 883 run with 6 failures identical on base 334865a07e (pre-existing, logged); test_finished_lanes_batch 8/8 OK; ArchiveCapped 3/3 OK` → no destructive sink reached (ok) [tree 7f7d6c312770] (2026-11-28T14:50:27Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge): two findings fixed test-first, one captured (T-7704). test_audit BriefSize+BriefSizeReal 14/14 OK; test_lanes 883 run with 6 failures identical on base 334865a07e (pre-existing, logged); test_finished_lanes_batch 8/8 OK; ArchiveCapped 3/3 OK` → _shape_run outside the archive except (fixed) [tree 7f7d6c312770] (2026-11-28T14:50:27Z)
- `cd plugin/tests && python3 -m unittest test_lanes.ArchiveCapped test_finished_lanes_batch` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T14:50:27Z [ran] [tree 7f7d6c312770] [world c30dcdb9a4] (2026-11-28T14:50:47Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge): two findings fixed test-first, one captured (T-7704). test_audit BriefSize+BriefSizeReal 14/14 OK; test_lanes 883 run with 6 failures identical on base 334865a07e (pre-existing, logged); test_finished_lanes_batch 8/8 OK; ArchiveCapped 3/3 OK` → test bound now distinguishes the cap (fixed) [tree 7f7d6c312770] (2026-11-28T14:50:47Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge): two findings fixed test-first, one captured (T-7704). test_audit BriefSize+BriefSizeReal 14/14 OK; test_lanes 883 run with 6 failures identical on base 334865a07e (pre-existing, logged); test_finished_lanes_batch 8/8 OK; ArchiveCapped 3/3 OK` → no destructive sink reached (ok) [tree 7f7d6c312770] (2026-11-28T14:50:47Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge): two findings fixed test-first, one captured (T-7704). test_audit BriefSize+BriefSizeReal 14/14 OK; test_lanes 883 run with 6 failures identical on base 334865a07e (pre-existing, logged); test_finished_lanes_batch 8/8 OK; ArchiveCapped 3/3 OK` → _shape_run outside the archive except (fixed) [tree 7f7d6c312770] (2026-11-28T14:50:47Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ArchiveCapped` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: ArchiveCapped 0s; cpu 1.2 s) / OK [ran] [tree 3947cb67dd4f77a9aa1a0ad9a9235919dfb466dc] [world c30dcdb9a4] (2026-11-28T14:51:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3947cb67dd4f] (2026-11-28T15:35:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3947cb67dd4f] (2026-11-28T15:35:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3947cb67dd4f] (2026-11-28T15:35:29Z)
## Log
- 2026-11-26T01:51:42Z created
- 2026-11-27T12:25:15Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_finished_lanes_batch.py
- 2026-11-28T14:28:17Z lane: ~/.claude/foreman.lanes/T-6832 on foreman/T-6832
- 2026-11-28T14:28:19Z focused
- 2026-11-28T14:28:19Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-28T14:31:09Z scope widened to plugin/lib/sampo/redfirst.py: its capped _archive(env=) is the reader lanes' archive calls reuse (T-6329)
- 2026-11-28T14:32:26Z scope widened to plugin/tests/test_audit.py: the T-5971 brief-cap, unlink, id and failed-write tests sit beside BriefSizeReal
- 2026-11-28T14:33:09Z scope widened to plugin/lib/sampo/cli.py: the T-5971 caps (PAST_CHARS, NITS_CHARS), the id refusal, the bodies unlink and the failed-write drop live there
- 2026-11-28T14:33:10Z hypothesis: the four T-5971 reds were one missing size cap plus three unguarded write/unlink/id paths; the edits cover each; it rules out a count-cap-only fix
- 2026-11-28T14:36:53Z decision: NITS_CHARS=2400 (not 1600): real briefs carry 1757-2066 nits chars; 1600 failed the 80% REAL floor for T-5982/T-5985. PAST_CHARS=1000; the nits test bound is 2400+60
- 2026-11-28T14:37:11Z set tier=M
- 2026-11-28T14:37:11Z approach: T-5971 caps past findings (PAST_CHARS=1000) and past nits (NITS_CHARS=2400) by size, refuses non-T-NNNN ids before joining paths, broadens the touched-file unlink to OSError, drops a stale review.md when a brief write fails. T-6329 routes both lanes archive reads through redfirst's capped stream (_extract_archive). Alternatives considered: count-only caps (rejected: a long history of long nits still blows the 8000-char brief), lowering the REAL nits floors (rejected: weakens the regression guard).
- 2026-11-28T14:43:22Z pre-existing: test_lanes has 6 failures on base 334865a07e as well (LaneStart lease-take timeout, BuilderChores multiedit, DerivedChangelog x2, Lanes without-edit, RecoverAfterStop); not caused by T-6832
- 2026-11-28T14:50:07Z scope: redfirst.py (owns the capped archive reader T-6329 reuses), cli.py (T-5971 caps, id refusal, unlink guard), test_audit.py (T-5971 tests, incl. the reason parameter on lane())
- 2026-11-28T14:50:55Z affected tests waived: worker lane: sampo run's train runs the full gate at merge and a worker may not run sampo check; the affected set is 212 files, too many for a close. Direct runs above: test_audit BriefSize 14/14, tes
- 2026-11-28T14:50:58Z done
- 2026-11-28T14:51:06Z committed 45a1f49638 (6 files)
- 2026-11-28T14:51:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T15:54:03Z merged foreman/T-6832 in merge train
- 2026-11-28T15:54:06Z lane removed: ~/.claude/foreman.lanes/T-6832
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
long-history brief nits part: 2474 chars uncapped vs 1900 floor → capped at 2400; every brief under 8000
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a size cap needs a fixture that exceeds it: a count-bounded fixture passes with the cap removed
## Plan gaps
- failed first: step 2 T-6329: test-first: ArchiveCapped red on trunk
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/redfirst.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_audit.py
- plugin/lib/sampo/cli.py
