---
id: T-9314
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_site_sections.py]
depends_on: []
source: discovered
created: 2026-12-01T07:51:24Z
updated: 2026-12-01T08:20:32Z
asked: derived
base: e312e1fdbf9a98e74528dd290c4a87f81cff22f4
base_tree: d1802e428936e9dfba52c57ad7aa9ece9ccc6e15
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T07:56:23Z
plan0_scope: [plugin/tests/test_site_sections.py]
builder_model: haiku
review_tree: 352dbcdcd20d
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T08:00:30Z
returned_tip: 6a36eb84405b657d7878ca210ff794b7798ba7f1
reviewed_tip: 6a36eb84405b657d7878ca210ff794b7798ba7f1
accepted_tip: 6a36eb84405b657d7878ca210ff794b7798ba7f1
accepted_at: 1796112108.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T08:20:23Z
---
# test_site_sections.ProvingData red on trunk: parity per_class is {} where S/FEATURE n=5…
## Raw request
> test_site_sections.ProvingData red on trunk: parity per_class is {} where S/FEATURE n=5 matched=5 is expected; blocks T-3300's close (with test_site_build.ModelBench, already in T-9302)
## Interpretation
Reading 1 (chosen): the PROVING_PARITY fixture rows in plugin/tests/test_site_sections.py (lines 444-445) have no 'tokens' field, and shadow.ran() (shadow.py ~248-251, added by 07b569de80 T-8500) counts a row only when tokens is above 0 and the model has a family. rollup() (shadow.py ~259-268) drops the rows that are not ran, so per_class is {}. The rollup is right and the fixture predates the rule. Reading 2 (ruled out): the parity read or the rollup is broken for S/FEATURE rows. Ruled out: every row has a graded verdict, a claude_pass and a model family, so only tokens is missing. Shared cause with test_site_build.ModelBench: no. ModelBench (test_site_build.py:180-208) fails because research/models/bench.jsonl is gitignored (.gitignore:3), a different cause, so this plan does not touch it.
## Assumptions (confidence)
## Acceptance criteria
- [x] ProvingData reports the parity rollup with S/FEATURE n=5 matched=5 — verify with `python3 plugin/tests/run.py test_site_sections -k ProvingData`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: give each PROVING_PARITY row a positive tokens value so shadow.ran() counts it; likely outcome: the class passes and rollup() is unchanged. Option 2: change the code: drop the tokens rule from shadow.ran() so a row without tokens counts; likely outcome: the test passes; fails if: the empty-diff dud builds of T-8197 read as matches again. Option 3: do less: in test_the_parity_rollup_rides_with_the_runs assert only the row count and the matches list and drop the per_class value; likely outcome: the test is green; fails if: a regression in the per_class rollup goes unseen. Choice 1 (85%): the rule is deliberate and the fixture is the part that predates it, so only the fixture changes.
## Risks and rollback
per_model and matches may also depend on ran(); the class run shows it. Only plugin/tests/test_site_sections.py changes, and ModelBench stays as it is.
## Execution prompt
## Steps
1. [x] Red first: run test_site_sections -k ProvingData alone on the start tree (per_class is {}); sampo task prove
2. [x] Confirm in shadow.py ran() (~248-251) that a row needs tokens above 0 and a model family
3. [x] In plugin/tests/test_site_sections.py PROVING_PARITY (444-445) add a positive tokens value to each row
4. [x] Run the class; both ProvingData tests pass. ModelBench is not touched: its cause is the gitignored bench.jsonl (already in T-9302)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_site_sections -k ProvingData 2>&1 | tail -60` → ✗ exit 1 · Ran 3 tests in 8.1s (1 jobs, 14 at a time; slowest: ProvingData 0s; cpu 5.9 s) / FAILED (1 classes: test_site_sections.ProvingData) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:56:58Z)
- (step 1) `python3 plugin/tests/run.py test_site_sections -k ProvingData` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 14 at a time; slowest: ProvingData 0s; cpu 5.8 s) / FAILED (1 classes: test_site_sections.ProvingData) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:58:01Z)
- (step 1) `python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 14 at a time; slowest: ProvingData 0s; cpu 1.2 s) / OK [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:58:01Z)
- (step 2) `grep -n -A2 'def ran' plugin/lib/sampo/shadow.py` → exit 0 · 249-    """True when a shadow row is a build that ran: it spent tokens and names its model. A row with 0 tokens or no model / 250-    never ran (T-8197: the 65 dud builds of 2026-11-27 agreed on empty diffs, which read as matches).""" [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:58:49Z)
- (step 4) `python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 14 at a time; slowest: ProvingData 0s; cpu 1.3 s) / OK [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:58:52Z)
- (ac 1) `python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 14 at a time; slowest: ProvingData 0s; cpu 1.3 s) / OK [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:58:58Z)
- (step 3) `grep -n '"tokens": 1200' plugin/tests/test_site_sections.py` → exit 0 · 445:                   "tokens": 1200,  # T-8500: a row counts as run only when it spent tokens (shadow.ran) [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:58:59Z)
- (audit self) `self-review of the diff` → Fixture-only change: one tokens field (1200) on each PROVING_PARITY row, the key shadow.ran() reads (shadow.py:248-251) and the writer stores as int (shadow.py:234). Class S/FEATURE matches the writer's tier/type. No def body changed, no production code touched, ModelBench untouched. Module: 24 OK. [tree 0a8e946308c0] (2026-12-01T07:59:12Z)
- (ac 1) `python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T07:58:58Z [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:59:52Z)
- `python3 plugin/tests/run.py test_site_sections` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 14 at a time; slowest: ; cpu 3.2 s); 24 more green in the cache / OK [ran] [tree 0a8e946308c0] [world c30dcdb9a4] (2026-12-01T07:59:52Z)
- (audit self) `self review of the one-line fixture diff (intent, edge: the tokens key matches shadow's writer; no adversary lens: no auth, crypto, secrets, exec or deserialization). Red on start tree and green here recorded by sampo task prove and the step evidence.` → no findings [tree 0a8e946308c0] (2026-12-01T07:59:52Z)
- (ac 1) `python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 14 at a time; slowest: ProvingData 0s; cpu 1.3 s) / OK [ran] [tree 352dbcdcd20d78bbdaaeb472481c4ced9e9bceef] [world c30dcdb9a4] (2026-12-01T08:00:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 352dbcdcd20d] (2026-12-01T08:01:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 352dbcdcd20d] (2026-12-01T08:01:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 352dbcdcd20d] (2026-12-01T08:01:36Z)
## Log
- 2026-12-01T07:51:24Z created
- 2026-12-01T07:55:31Z set scope=['plugin/tests/test_site_sections.py']
- 2026-12-01T07:56:21Z lane: ~/.claude/foreman.lanes/T-9314 on foreman/T-9314
- 2026-12-01T07:56:23Z focused
- 2026-12-01T07:56:23Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T07:56:41Z focused
- 2026-12-01T07:59:41Z follow-ups settled: f-351ba8ee dropped
- 2026-12-01T07:59:59Z done
- 2026-12-01T08:00:10Z committed 100ee7307f (2 files)
- 2026-12-01T08:00:30Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:20:23Z merged foreman/T-9314 in merge train
- 2026-12-01T08:20:32Z lane removed: ~/.claude/foreman.lanes/T-9314
## Follow-ups captured
- [dropped: filed as T-9316 (the same prove gap)] FIX: sampo task prove calls a fixture-only trunk-red repair not proved: _repair_touches_red needs the named test's def body to change, so a module-level fixture fix (T-9314) reads red-but-unproved though its red and green are recorded (f-351ba8ee folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8312 [FIX M, done, 3 steps] Batch: place.py drops the model answer on the …; Bench swe: T-3775 item 2 (matplotlib P2…; Bench swe: git add -u drops … — lesson: A test t…
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-3971 [FEATURE M, blocked, 4 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section — lesson: A stage that c…
- decision 2026-11-28: T-7366: the shadow graded gate stays (66d392562, T-7026); the fixtures gain graded, the key case S/feature is not the cause
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Files touched
- plugin/tests/test_site_sections.py
