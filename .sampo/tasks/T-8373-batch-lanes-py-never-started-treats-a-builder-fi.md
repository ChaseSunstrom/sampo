---
id: T-8373
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/drill.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_drill.py, plugin/tests/test_audit.py, plugin/tests/test_pilotsig.py, plugin/tests/test_lanes.py, plugin/tests/test_leases.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_claude_gate.py, plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/release.py, plugin/lib/sampo/new.py, plugin/lib/sampo/auditrun.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T23:26:58Z
updated: 2026-12-03T06:52:42Z
asked: derived
batch: [T-7006, T-7460, T-7554, T-7615, T-7617, T-7618, T-7655, T-8261]
inferred_deps: [T-5584]
inferred_why: T-5584: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_stall, python3 plugin/tests/run.py test_wait_deadline, python3 plugin/tests/run.py test_lanepilot]
lane_branch: foreman/T-8373
base: 6f0db4a2f55557882e3ee4af5b051bbd3d4a894e
base_tree: afeb5705c6211ee385eb75d32fb910ebd0b4caff
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-12-01T21:41:32Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/drill.py, plugin/lib/sampo/lanepilot.py]
builder_model: haiku
paused_tree: 9220c24edf44774ce5e3ca7d1593dc93569693d4
run_kept: ~/.claude/foreman.lanes/T-8373
parked_tip: 6f0db4a2f55557882e3ee4af5b051bbd3d4a894e
parked_for: T-9779
builder: 2026-12-03T06:52:42Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: lanes.py never_started treats a builder…; FIX: the no-lead drill's deadline kills…; Pilot findings: a review lin…
## Raw request
> T-7006: lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while T-6977's stale window is FM_BRIEF_STALE_H (6 h): two clocks for one question; derive both from one constant and document FM_BRIEF_STALE_H
> (a follow-up captured on T-6355)
> T-7460: FIX: the no-lead drill's deadline kills only the stage's process group: a Claude session started with its own session (serve.py start_new_session) survives the 150-minute kill. Kill the stage's descendants too (drill.py _run_stage; siblings lanes.py:1350, lanes.py:1536, bisecthunk.py:24, callcards.py:803, cli.py:4509 share the pattern). Test: a grandchild with setsid is gone after the deadline.
> T-7554: Pilot findings: a review line 'No finding here is HIGH' is read as a HIGH finding (finding_severity_anywhere backstop in auditrun.py:241 and core.py:5234). Seen on T-6032 00:23. Part of T-6037, left out of T-6836 because auditrun.py and core.py are outside its scope.
> (a follow-up captured on T-6836)
> T-7615: the private-sink commit-message detector misses list-form and tuple-form argv (lanes.py:8288, new.py:203); annotated tag -m not seen (release.py:2151); ratchet should be assertEqual or lowered as the count falls
> (a follow-up captured on T-5807)
> T-7617: commit-message detector misses list/tuple argv and Starred args (lanes.py:8288, new.py:203) and annotated-tag -m (release.py:2151); fixed text only, so no leak today (reviewer LOW)
> (a follow-up captured on T-5807)
> T-7618: lane placeholders: '?' rows remain in the resume brief's findings section (lanes.py _findings_section) and in say's rows (_say_row, _say_finding); route them through the T-6037 _fix_line rule
> (a follow-up captured on T-5807)
> T-7655: FIX: the claude -p start scan (T-5584 test) misses a starred argv: pilotsig.py:1076 builds [*claude_cmd(), "-p", ...] and no test sees it; extend claude_p_argv to any list holding a "-p" literal beside a starred element
> (a follow-up captured on T-6188)
> T-8261: FIX: lane start catches every error from release_own, not only lock and OSError (lanes.py:1084)
## Interpretation
Reading 1: do T-7006, T-7460, T-7554, T-7615, T-7617, T-7618, T-7655, T-8261 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8373. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7006: lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while… works — verify with `python3 plugin/tests/run.py test_lanes -k NeverStarted`
- [ ] T-7460: FIX: the no-lead drill's deadline kills only the stage's process group: a Claude session… works — verify with `python3 plugin/tests/run.py test_drill -k Descendant`
- [ ] T-7554: Pilot findings: a review line 'No finding here is HIGH' is read as a HIGH finding… works — verify with `python3 plugin/tests/run.py test_audit -k NoFindingHigh`
- [ ] T-7615: The private-sink commit-message detector misses list-form and tuple-form argv… works — verify with `python3 plugin/tests/run.py test_lanes -k CommitMessage`
- [ ] T-7617: Commit-message detector misses list/tuple argv and Starred args (lanes.py:8288,… works — verify with `python3 plugin/tests/run.py test_lanes -k StarredArgv`
- [ ] T-7618: Lane placeholders: '?' rows remain in the resume brief's findings section (lanes.py… works — verify with `python3 plugin/tests/run.py test_lanes -k Placeholder`
- [ ] T-7655: FIX: the claude -p start scan (T-5584 test) misses a starred argv: pilotsig.py:1076… works — verify with `python3 plugin/tests/run.py test_pilotsig -k ClaudePArgv`
- [ ] T-8261: lane start still takes its scope when release_own raises a non-lock error — verify with `python3 plugin/tests/run.py test_leases`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member in the module that owns its code (lanes, pilotsig, drill, auditrun) and extend the existing detector and scan tests; fails if: a detector fix changes output for a commit message that has no leak. 2. do less: fix the two detector members (T-7615, T-7617) and skip the placeholder and drill members; likely outcome: the orphaned Starred-argv and '?' row gaps remain. 3. one shared argv walker used by every detector and scan (lanes, new, release, pilotsig); fails if: the callers need different argv shapes and the walker over-matches. Choice 1 (60%): each member names its file and line, so local fixes keep the change reviewable, and the shared walker is held back unless the detectors keep diverging.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_fix.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] T-7006: lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while…
2. [x] T-7460: FIX: the no-lead drill's deadline kills only the stage's process group: a Claude session…
3. [x] T-7554: Pilot findings: a review line 'No finding here is HIGH' is read as a HIGH finding…
4. [x] T-7615: The private-sink commit-message detector misses list-form and tuple-form argv…
5. [x] T-7617: Commit-message detector misses list/tuple argv and Starred args (lanes.py:8288,…
6. [x] T-7618: Lane placeholders: '?' rows remain in the resume brief's findings section (lanes.py…
7. [x] T-7655: FIX: the claude -p start scan (T-5584 test) misses a starred argv: pilotsig.py:1076…
8. [x] T-8261: wrap the release_own call in lanes.py _start so any Exception is a note, not a failed start
## Resume here
<!-- auto -->
- 2026-12-01T21:57:13Z step 1/8: T-7006: lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while…
- git: foreman/T-8373; 11 uncommitted: CHANGELOG.md, plugin/lib/sampo/drill.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_audit.py, plugin/tests/test_claude_gate.py, plugin/tests/test_drill.py, plugin/tests/test_lanes.py, plugin/tests/test_leases.py, plugin/tests/test_pilotsig.py
- touched since last checkpoint: plugin/tests/test_claude_gate.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/drill.py, plugin/tests/test_leases.py, plugin/lib/sampo/release.py, plugin/tests/test_lanes.py, plugin/tests/test_private_sink_inventory.py, CHANGELOG.md
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k NeverStarted` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: NeverStarted 0s; cpu 1.4 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:30Z)
- (step 2) `python3 plugin/tests/run.py test_drill -k Descendant` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: Descendant 3s; cpu 1.1 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:36Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k NoFindingHigh` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: NoFindingHigh 0s; cpu 1.3 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:39Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k CommitMessage` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: CommitMessage 0s; cpu 1.4 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:42Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k StarredArgv` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: StarredArgv 0s; cpu 1.4 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:46Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k Placeholder` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: Placeholder 0s; cpu 1.4 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:49Z)
- (step 7) `python3 plugin/tests/run.py test_pilotsig -k ClaudePArgv` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: ClaudePArgv 0s; cpu 1.4 s) / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:11:53Z)
- (step 8) `python3 plugin/tests/run.py test_leases` → exit 0 · Ran 1 tests in 34.1s (1 jobs, 14 at a time; slowest: Recover 0s; cpu 26.8 s); 4 more green in the cache / OK [ran] [tree 9220c24edf44] [world c30dcdb9a4] (2026-12-01T22:12:29Z)
## Log
- 2026-11-29T23:26:58Z created
- 2026-11-30T02:26:20Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:26:38Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/drill.py, plugin/lib/sampo/lanepilot.py
- 2026-12-01T21:41:29Z lane: ~/.claude/foreman.lanes/T-8373 on foreman/T-8373
- 2026-12-01T21:41:32Z focused
- 2026-12-01T21:41:32Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-12-01T21:44:43Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/drill.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_drill.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_pilotsig.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_leases.py', 'plugin/tests/test_private_sink_inventory.py', 'plugin/tests/test_claude_gate.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/new.py', 'plugin/lib/sampo/auditrun.py']
- 2026-12-01T21:44:45Z widen scope: test files and the sink/pilot/audit modules the batch's members name (T-7460, T-7554, T-7615/7617, T-7655 touch them); reason: each member's test and fix live there
- 2026-12-01T21:56:40Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/drill.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_drill.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_pilotsig.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_leases.py', 'plugin/tests/test_private_sink_inventory.py', 'plugin/tests/test_claude_gate.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/new.py', 'plugin/lib/sampo/auditrun.py', 'CHANGELOG.md']
- 2026-12-01T21:56:41Z scope widened: CHANGELOG.md (the T-7006/T-7460/T-7618 notes), release.py (T-7615 tag message routed), test_private_sink_inventory.py (T-7615 detector and reviewed sinks)
- 2026-12-01T22:12:42Z blocked: Batch done, 8/8 step evidence green, but two trunk-level reds block the close: (1) test_private_sink_inventory.test_the_target_the_walk_cannot_place_does_not_grow is 247 vs cap 240 (already 249 at HEAD; tracked as T-9690, cap not raised); (2) test_lanepilot_fix.AfterSession's two andon-note tests fail at the close with 'the close would refuse this lane: an open andon in the lane's ANDON.md' (not in this diff; HEAD run not verified). Changes are uncommitted in the lane worktree.
- 2026-12-03T06:43:14Z lane removed: ~/.claude/foreman.lanes/T-8373 (branch foreman/T-8373 kept: not merged)
- 2026-12-03T06:46:12Z unblocked
- 2026-12-03T06:52:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8373.builder.md
## Follow-ups captured
- [ ] FEATURE: test_private_sink_inventory: the unplaced-write ratchet is 249 vs cap 240 at HEAD (trunk red before T-8373); place or route ~9 writes or measure a new cap (f-ef582ef2 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-11-28: T-6836: the No-finding-HIGH parse backstop (core.finding_severity_anywhere) stays captured as T-7554, not fixed here
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_core.py, plugin/tests/te…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/drill.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
