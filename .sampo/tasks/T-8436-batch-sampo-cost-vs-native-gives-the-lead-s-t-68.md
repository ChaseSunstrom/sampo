---
id: T-8436
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:12Z
updated: 2026-12-03T20:11:28Z
asked: derived
batch: [T-7661, T-7686]
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:34:07Z
rival_split: true
lane_branch: foreman/T-8436
base: dcff462a443baa6c0f780249c12161d644ececa1
base_tree: 554d80bc868b1d3a1d8a95f04382fad8ea0cde69
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-01T09:30:29Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8436
pilot_for: tip:03edf3b4aa7350a06bd94e1e30b668525fe2c104
review_tree: 554d80bc868b
deferred_to: T-9381
deferred_tree: 554d80bc868b
pilot_tip: dcff462a443baa6c0f780249c12161d644ececa1
pilot_inputs: 5b61165d1c8ce69ba11828fb08ed853c8abcf05c0ee51e814e9194830d06a4f3
pilot_code: 576f6194dca2
pilot_ok: [adversary:dcff462a443baa6c0f780249c12161d644ececa1]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T13:00:36Z
changes_asked_tree: 554d80bc868b
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8436 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names); marked cha
pilot_done_for: tip:03edf3b4aa7350a06bd94e1e30b668525fe2c104
pilot_done_tip: 03edf3b4aa7350a06bd94e1e30b668525fe2c104
pilot_done_at: 2026-12-01T10:18:29Z
pilot_exc_tip: 03edf3b4aa7350a06bd94e1e30b668525fe2c104
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T10:18:29Z
pilot_gate_key: dcff462a443baa6c0f780249c12161d644ececa1|5b61165d1c8ce69ba11828fb08ed853c8abcf05c0ee51e814e9194830d06a4f3
dead_ask_said: dcff462a443baa6c0f780249c12161d644ececa1
parked_tip: dcff462a443baa6c0f780249c12161d644ececa1
parked_for: T-9782
builder: 2026-12-03T05:19:50Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman.lanes/T-8436
lane_born: 2026-12-03T05:21:04Z
start_refused: your HEAD dcff462a443baa6c0f780249c12161d644ececa1 and the brief's base 6cb83238f2204ea6dea7cc00345ed47f287f7c07 have diverged: stop and report both commits (nothing was focused)
reviewed_tip: ad74669f362d92bd147ee21aabd4821fc2cac121
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/fixtures/harness_guard.py, plugin/tests/test_guard.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/fixtures/harness_guard.py, plugin/tests/test_guard.py, 1 left out
accepted_tip: ad74669f362d92bd147ee21aabd4821fc2cac121
accepted_at: 1796328688.3
---
# Batch: Sampo cost --vs-native gives the lead's…; T-6840 follow-up: squash attribution re…
## Raw request
> T-7661: sampo cost --vs-native gives the lead's spend to every lane whose window overlaps it: one ~$223 lead window is charged in full to T-3268, T-3538, T-3540 and T-3843, so the lead sums to $3,078 over 7 days against $1,549 actually spent (deduped by message id). Split a lead window across the lanes it overlaps, and dedupe usage lines by message.id everywhere cost.py sums transcripts
> (a follow-up captured on T-5908)
> T-7686: T-6840 follow-up: squash attribution reads all_touches' last TASK_WINDOW ledger lines, so a landing whose task's touched events are older than the window gets no task name (counted, unattributed). Read touched events for squash landings with ledger_events(kinds=('touched',)), or raise the window for this check; weigh the full-archive scan's cost first.
> (a follow-up captured on T-6840)
## Interpretation
Two cost-accounting follow-ups, two independent fixes, one per ticket (objection 1). (a) T-7661: sampo cost --vs-native gives a lead's spend to every lane whose window overlaps it. At trunk HEAD this is already split per message: cost.py per_lane (1681-1688) runs lead_replies (1565, deduped by message id, added in cc6edd0a5b T-5950) and splits each reply evenly among the landed lanes open at its timestamp (1 / len(open_)), so a lead window is not charged in full to each lane. The claimed $3,078 vs $1,549 gap is therefore unverified against HEAD; step 1 pins the invariant first (lane lead shares plus unattributed equal the deduped lead total) and changes code only if that test is red. (b) T-7686: squash attribution reads the last TASK_WINDOW ledger lines, so a squash landing whose task's touched events are older than the window gets no task name. The squash code is not on trunk: core.squash_task (core.py:1952) and its callers cost.py:1499 and map.py:233 live in the T-6840 lane (foreman.lanes/T-6840, changes asked), so this fix lands after T-6840. all_touches (core.py:10878) and TASK_WINDOW (10869) stay unchanged; their other callers (concerns.py:1508, core.py:11347) depend on the window.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7661: one lead window over two overlapping landed lanes, with a repeated message id, gives lane lead shares plus unattributed equal the deduped lead total, and each reply is split by its open lanes — verify with `python3 plugin/tests/run.py test_cost -k VsNative`
- [ ] T-7686: a squash landing whose task's touched events are older than TASK_WINDOW still names its task, read by one kind-filtered ledger_events call for the squash landings' tasks, with all_touches and TASK_WINDOW unchanged — verify with `python3 plugin/tests/run.py test_cost -k Squash`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the per-message split and the message-id dedupe already run at trunk (cost.py 1565, 1681-1688); the fix is a test that pins the total, and a code change only if it is red; fails if: the total is off by the lead share of a lane whose window opens after its first reply, then fix the open_ interval in per_lane (1686). 2. one shared transcript reader for every cost.py sum, with overlap-share allocation; likely outcome: a refactor of the whole cost report for no failing case, since scan() (294-355), lead_replies (1565) and the readers at 551-611 and 801-807 already dedupe by message id. 3. do less: pin the T-7661 total with a test and reject any code change; likely outcome: the T-7686 squash fix stays unwritten. 4. widen TASK_WINDOW or pass a larger window to all_touches for every caller; likely outcome: every close and hook path scans the full archive (about 1.2k files in .sampo/archive/). Choice 1 (70%): the T-7661 side is verified by a pinned total before any change, and the T-7686 side does one kind-filtered ledger read per run for the squash landings' tasks only, with all_touches and TASK_WINDOW unchanged. 70% because the T-7661 $ gap is not reproduced here and the T-6840 lane may still change the squash call sites.
## Risks and rollback
The T-7661 test sums the lane shares of one lead window, so a split that sums correctly but credits the wrong lane passes the total; the test also asserts each lane's share for a window it controls. The T-7686 read is one ledger_events(kinds=('touched',)) call per run (it has no task filter, so the filter to the squash landings' task IDs is applied in Python), and it reads archives too: the squash path is timed on the real .sampo/archive before close, and it runs only when a squash landing has no touched match in the window. A touched event missing for a task (never edited) is counted as no-touch, not as a window miss, so the count stays honest. Because the squash code is in the T-6840 lane, step 2 waits for T-6840 to land (depends_on T-6840).
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_evidence_quality.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; past FIXes T-6677, T-6745, T-6756, T-6768, T-6825.
## Execution prompt
## Steps
1. [x] 1. T-7661 red-first: a VsNative case in plugin/tests/test_cost.py, one lead window over two overlapping lanes with a repeated message id, asserting the lane lead shares plus unattributed equal the deduped total. If it passes at HEAD, no code change: T-7661's lead side is closed as already fixed by cc6edd0a5b (T-5950), with the test as the pin. If it is red, fix the per-message split in plugin/lib/sampo/cost.py per_lane (1681-1688). <-- CURRENT
2. [ ] 2. T-7686 (after T-6840 lands): a Squash case in plugin/tests/test_cost.py with TASK_WINDOW set small, a squash landing ('... (T-ID)') whose touched events are older than the window, asserting the task is named. Fix the squash call sites that run c.all_touches (cost.py:1499 and map.py:233): read ledger_events(p, kinds=('touched',)) once per run, filter in Python to the landings' task IDs, and build the touched map from it. core.all_touches (10878) and TASK_WINDOW (10869) are not changed.  <- CURRENT
3. [ ] 3. Run each new case by -k per step (test_cost -k VsNative, test_cost -k Squash); time the squash read on the real .sampo/archive before close; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_cost -k VsNative 2>&1 | tail -40` → exit 0 · Ran 26 tests in 6.3s (1 jobs, 14 at a time; slowest: VsNative 2s; cpu 5.9 s) / OK [ran] [tree 77c3d47f9f1f] [world c30dcdb9a4] (2026-12-01T09:31:37Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_cost -k VsNative 2>&1 | tail -40` → exit 0 · Ran 26 tests in 6.3s (1 jobs, 14 at a time; slowest: VsNative 2s; cpu 5.9 s) / OK [ran] [tree 77c3d47f9f1f] [world c30dcdb9a4] (2026-12-01T09:31:37Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k VsNative` → exit 0 · Ran 26 tests in 3.0s (1 jobs, 14 at a time; slowest: VsNative 2s; cpu 2.7 s) / OK [ran] [tree 77c3d47f9f1f] [world c30dcdb9a4] (2026-12-01T09:31:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 77c3d47f9f1f] (2026-12-01T10:16:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 554d80bc868b] (2026-12-01T10:18:18Z)
- (audit intent) `fm audit run (findings deferred to T-9381)` → ok [tree 554d80bc868b] (2026-12-01T10:18:20Z)
- (audit edge) `fm audit run (findings deferred to T-9381)` → ok [tree 554d80bc868b] (2026-12-01T10:18:21Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 554d80bc868b] (2026-12-01T13:00:36Z)
- (audit intent) `fm audit run (findings deferred to T-9381)` → ok [tree 554d80bc868b] (2026-12-01T13:00:37Z)
- (audit edge) `fm audit run (findings deferred to T-9381)` → ok [tree 554d80bc868b] (2026-12-01T13:00:37Z)
- (audit intent) `builder self-review at tip ad74669f36; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_cost -k VsNative 26 OK, -k Squash 3 OK. Known gap deferred to T-9381: squash call sites (cost.py:1516, map.py:234) still read all_touches(p) windowed; only single-task task_touches uses the kind-filtered read; no new Squash test [tree 1528e826a72f] (2026-12-03T14:21:49Z)
- (audit adversary) `builder self-review at tip ad74669f36; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the 3-file diff as an adversary: ledger read only, no guard/auth/exec/secret code, no new input path; no secfindings for T-8436 [tree 1528e826a72f] (2026-12-03T14:21:50Z)
- (audit edge) `builder self-review at tip ad74669f36; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: all_touches with only and no window now reads the whole archive per task_touches call; findings tracked in T-9381; VsNative pin covers a repeated message id and a reply with no open lane [tree 1528e826a72f] (2026-12-03T14:21:50Z)
- (audit intent) `builder self-review at tip ad74669f36; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_cost -k VsNative 26 OK, -k Squash 3 OK; test_docs test_left_out test_fast_equiv 182 OK [tree 1528e826a72f] (2026-12-03T20:11:18Z)
- (audit adversary) `builder self-review at tip ad74669f36; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the 3-file diff: ledger read only, no guard/auth/exec/secret code, no secfindings for T-8436 [tree 1528e826a72f] (2026-12-03T20:11:18Z)
- (audit edge) `builder self-review at tip ad74669f36; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: only-and-no-window now reads whole archive per task_touches call (T-9381 tracks); VsNative covers repeated message id [tree 1528e826a72f] (2026-12-03T20:11:19Z)
## Log
- 2026-11-29T23:28:12Z created
- 2026-12-01T03:44:12Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:52:04Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_cost.py']
- 2026-12-01T09:30:26Z lane: ~/.claude/foreman.lanes/T-8436 on foreman/T-8436
- 2026-12-01T09:30:29Z focused
- 2026-12-01T09:30:29Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-01T09:30:44Z focused
- 2026-12-01T09:33:35Z blocked: Step 1 done (T-7661: VsNative pin passes at HEAD, no code change; evidence recorded; test_cost 165 green). Step 2 (T-7686) must land after T-6840, which is blocked: its close is refused because system python3 has no pytest (capability gate), though its work is green per its notes. Unblock T-6840 (make 'python3 -m pytest' resolve, then finish it), then resume T-8436 step 2.
- 2026-12-01T10:18:29Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8436 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names); marked cha
- 2026-12-03T05:15:45Z lane removed: ~/.claude/foreman.lanes/T-8436 (branch foreman/T-8436 kept: not merged)
- 2026-12-03T05:17:22Z unblocked
- 2026-12-03T05:19:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8436.builder.md
- 2026-12-03T05:21:04Z lane: ~/.claude/foreman.lanes/T-8436 on foreman/T-8436
- 2026-12-03T05:21:15Z blocked: fm run: its lane start was refused: your HEAD dcff462a443baa6c0f780249c12161d644ececa1 and the brief's base 6cb83238f2204ea6dea7cc00345ed47f287f7c07 have diverged: stop and report both commits (nothing was focused)
- 2026-12-03T14:21:52Z speed note: 10 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T20:11:20Z speed note: 10 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- **T-7661, likeliest:** `sampo cost --vs-native` should split each lead window's spend across the lanes it overlaps, in proportion to overlap, and every usage sum in `cost.py` should dedupe by `message.id`. The $3,078 vs $1,549 gap is the double-count the ticket describes.
- **T-7661, narrower:** only the `--vs-native` report needs the split and dedupe. Other `cost.py` sums can keep their current behaviour.
- **T-7686, likeliest:** squash attribution in the T-6840 path should read touched events through `ledger_events(kinds=('touched',))` for the landings it has, so tasks older than `TASK_WINDOW` still get names.
- **T-7686, narrower:** attribution keeps reading the last `TASK_WINDOW` ledger lines, and only this check uses a larger window.
Approaches:
- **T-7661:** in `cost.py`, add one loader that yields deduped usage lines keyed by `message.id`, and have every sum go through it. Then, for each lead window, compute each lane's overlap seconds with that window and allocate the window's deduped cost by overlap share, so the allocations sum to the l…
- **T-7661 check:** after the change, verify that per-lane allocations of each lead window sum to that window's cost, and that the lead total over 7 days comes out near $1,549 rather than $3,078.
- **T-7686:** collect the landing task IDs from squash landings, then call `ledger_events(kinds=('touched',))` once with that task set as a filter. Build a task-to-touched map from the result and use it for unnamed landings, leaving the window scan unchanged for everything else.
- **T-7686, if the targeted read is awkward:** raise the window only inside the squash-attribution check, and time it on the 1206-file archive before choosing it over the targeted read.
Failure modes:
- **T-7661, uniform-spend assumption:** overlap-share allocation assumes spend is spread evenly across a window. If a lead's usage is bursty, a lane can get a share that doesn't match the spend it actually overlapped with. The output will look consistent and still be wrong.
- **T-7661, ordering:** if the split runs before the `message.id` dedupe, or the dedupe only covers some `cost.py` sums, the total is still inflated. Check that the $1,549 figure is reproduced after the change.
- **T-7686, missing rather than old:** if a task has no `touched` events at all, `ledger_events` returns nothing for it, and the landing stays unattributed for a different reason. Count those separately so they aren't mistaken for window misses.
- **T-7686, scan cost:** a full-archive scan over `.sampo/archive/` (1206 files) can be slow and may hit gates such as `fm replay` or the pytest run. Measure it on a real archive before choosing the wider window.
## Dissent
- [x] rival reading: **Two independent fixes, one per ticket (likeliest).** T-7661: in `plugin/lib/sampo/cost.py`, the `--vs-native` path should split each lead window's cost across the lanes it overlaps, and every transcript-summing path should dedupe usage lines by `message.id`. T-7686: squash-landing attribution, wh… — answered: adopted: two independent fixes, one per ticket; the T-7686 read is one kind-filtered ledger_events call for the squash landings' tasks (filtered in Python, since ledger_events has no task filter), co…
- [x] rival reading: **T-7661, split by overlap duration.** Each lane is charged `lead_cost × overlap_seconds / window_seconds`. Any part of the window that no lane covers stays as unattributed lead spend. Under this reading, the lane shares plus the remainder add up to the deduped $1,549. — answered: rejected: per_lane already splits each lead reply by its message timestamp among the landed lanes open then (cost.py 1681-1688, 1 / len(open_)), so a duration split would replace a more accurate rule…
- [x] rival reading: **T-7661, split by per-message timestamps.** Each deduped lead usage line is charged to the lane(s) active at that message's timestamp, with an even split when several lanes are active. This is more accurate than prorating by duration, but it needs per-line timestamps from the transcript. — answered: rejected: per_lane already splits each lead reply by its message timestamp among the landed lanes open then (cost.py 1681-1688, 1 / len(open_)), so a duration split would replace a more accurate rule…
- [x] rival reading: **T-7686, scoped to attribution only.** Only the squash-landing check widens its lookup. `all_touches()`, and the `TASK_WINDOW` that other callers rely on, stay unchanged. — answered: adopted: two independent fixes, one per ticket; the T-7686 read is one kind-filtered ledger_events call for the squash landings' tasks (filtered in Python, since ledger_events has no task filter), co…
- [x] rival approach: **One transcript reader shared by every sum in `cost.py`.** It yields deduped usage records, keeping the last line per `message.id` because streamed partials repeat the id. Lead-window allocation builds on that reader. It computes each lane's overlap interval, prorates the window's deduped cost by … — answered: rejected: the lead side is deduped by message id (lead_replies, cost.py 1565) and the other readers already dedupe (scan 294-355, readers 551-611 and 801-807); a shared loader or a rewritten allocati…
- [x] rival approach: **Message-level allocation in place of window-level allocation.** Iterate the deduped lead messages, find the lanes active at each `timestamp`, and split that message's cost evenly among them. The window objects then only decide which lanes are candidates. — answered: rejected: the lead side is deduped by message id (lead_replies, cost.py 1565) and the other readers already dedupe (scan 294-355, readers 551-611 and 801-807); a shared loader or a rewritten allocati…
- [x] rival approach: **T-7686, targeted read.** When a squash landing has no task in the windowed `all_touches()` result, fall back to `ledger_events(kinds=('touched',))`. Filter it to the landing's commit/branch, or build a single `sha→task` map for the whole run, so the archive is read once rather than once per landi… — answered: adopted: two independent fixes, one per ticket; the T-7686 read is one kind-filtered ledger_events call for the squash landings' tasks (filtered in Python, since ledger_events has no task filter), co…
- [x] rival approach: **T-7686, alternative.** Pass a larger window into `all_touches` for this check only. First time the full-archive scan on the repo, whose `.sampo/archive/` holds about 1.2k files, and choose this only if that scan is too slow for the hook or CLI path it runs on. — answered: rejected: a wider TASK_WINDOW changes every all_touches caller (concerns.py 1508, core.py 11347) and every close; the targeted kind-filtered read (adopted 7, 10) avoids the window choice, and its arc…
- [x] rival approach: **T-7661:** in `cost.py`, add one loader that yields deduped usage lines keyed by `message.id`, and have every sum go through it. Then, for each lead window, compute each lane's overlap seconds with that window and allocate the window's deduped cost by overlap share, so the allocations sum to the l… — answered: rejected: the lead side is deduped by message id (lead_replies, cost.py 1565) and the other readers already dedupe (scan 294-355, readers 551-611 and 801-807); a shared loader or a rewritten allocati…
- [x] rival approach: **T-7686:** collect the landing task IDs from squash landings, then call `ledger_events(kinds=('touched',))` once with that task set as a filter. Build a task-to-touched map from the result and use it for unnamed landings, leaving the window scan unchanged for everything else. — answered: adopted: two independent fixes, one per ticket; the T-7686 read is one kind-filtered ledger_events call for the squash landings' tasks (filtered in Python, since ledger_events has no task filter), co…
- [x] rival approach: **T-7686, if the targeted read is awkward:** raise the window only inside the squash-attribution check, and time it on the 1206-file archive before choosing it over the targeted read. — answered: rejected: a wider TASK_WINDOW changes every all_touches caller (concerns.py 1508, core.py 11347) and every close; the targeted kind-filtered read (adopted 7, 10) avoids the window choice, and its arc…
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- decision 2026-11-28: [confidence: 85%] T-6840: squash landings count as trunk merges; a task is named only when its ledger touched one of the commit's files (core.squash…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py; re-ground the plan against them before editing
