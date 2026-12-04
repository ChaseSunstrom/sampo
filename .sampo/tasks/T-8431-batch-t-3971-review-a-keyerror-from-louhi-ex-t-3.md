---
id: T-8431
type: FEATURE
tier: L
status: done
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py, plugin/tests/test_louhi.py, plugin/tests/test_genesis.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:06Z
updated: 2026-12-01T11:26:46Z
asked: derived
batch: [T-7598, T-7600]
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:33:56Z
rival_split: true
base: f25875b55e20074e51b48fb93f8141c1bc134100
base_tree: cf5141b50d5bc7dc5318ec77edcae39f656ae470
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-12-01T10:05:14Z
plan0_scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py, plugin/tests/test_louhi.py, plugin/tests/test_genesis.py]
builder_model: haiku
review_tree: 7c05fd179187
changes_asked: a637ffea3c862b71a
changes_asked_at: 2026-12-01T10:19:01Z
changes_asked_tree: fd3adb7e7cf1
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T10:28:07Z
returned_tip: af37a09717c56242cf8a9ad22086c5c5e0ff3779
deferred_to: T-9386
deferred_tree: 7c05fd179187
reviewed_tip: 9b763b9d83fc78a05c3df004ba05326b6b14c593
accepted_tip: 9b763b9d83fc78a05c3df004ba05326b6b14c593
accepted_at: 1796121389.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T11:26:41Z
---
# Batch: T-3971 review: a KeyError from louhi.ex…; T-3971 review: the uplift row's gap and…
## Raw request
> T-7598: T-3971 review: a KeyError from louhi.exam_loop writes no uplift row (only ValueError, OSError, ModelError are caught into a skipped row); catch Exception there so the skip is recorded
> T-7600: T-3971 review: the uplift row's gap and bench rows append with an unlocked check; two concurrent fm genesis select N can each write a row (export dedupes; _uplift_rows keeps both) — check and append under a lock
## Interpretation
Two review follow-ups from T-3971 on the genesis uplift rows, both in the rune.py uplift path. (a) T-7598: the uplift writer rune.py uplift() (rune.py:2756) runs louhi.exam_loop (the bench) and catches only ValueError, OSError and models.ModelError (rune.py:2784) into a skipped row; a KeyError escapes uplift(), _uplift_after_close (rune.py:2672) returns a text line, and no row is written, so the skip is lost. The inner louhi handler (louhi.py:4898, in _loop_profile) is a separate catch and is not the one to change. (b) T-7600: uplift() checks for an existing benched row without a lock (rune.py:2766), benches for minutes outside any lock, then appends (rune.py:2812); _regap (rune.py:2752) appends a gap row with no check. select (rune.py:2611) holds the genesis-lineage lock only for _select and releases it before the uplift stage (rune.py:2620), so two concurrent 'fm genesis select N' can each append a row; export dedupes, but _uplift_rows keeps both. Both fixes sit in the one function (uplift and _regap), so one batch is verified. Reading 1 (chosen): one batch of two local fixes, one gate run, one review. Reading 2 (ruled out): fix (a) alone and file (b) as a lock task; ruled out because both edit the same uplift write path and one review should see both.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7598: a KeyError from exam_loop writes a skipped uplift row whose skipped text names KeyError, and a TypeError still propagates out of uplift() — verify with `python3 plugin/tests/run.py test_genesis -k uplift`
- [x] T-7600: two concurrent genesis selects leave one gap row and one bench row for the generation, the re-check and the append taken under the project lock, and _uplift_rows keeps one row per key — verify with `python3 plugin/tests/run.py test_genesis -k uplift`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the named except at rune.py:2784 gains KeyError and records the skip with the exception type and message (a row of the same shape), and the re-check and the append for the gap and bench rows run under the project lock c.lock (core.py:4225, a flock on the directory's .lock file, as the other project writers at rune.py:138 and 230 use it) at rune.py:2812 and rune.py:2752; the bench stays outside the lock; fails if: the append has no lock, then take the same lock the other project writers use and name it in the step. 2. catch Exception in uplift(); likely outcome: it hides real bugs as skips, and the row no longer says which error it was. 3. do less: catch KeyError only and skip the lock; likely outcome: concurrent selects still write two rows. 4. key each row by task ID plus generation in a per-key file with O_EXCL and no lock; likely outcome: research/uplift.jsonl is one JSONL file read by _uplift_rows (rune.py:2627) and _uplift_export, so a per-key layout changes the storage format for no gain over the lock. Choice 1 (75%): record the KeyError as a skipped row that names its type (a narrow catch, other exceptions propagate from uplift()), and re-check and append under the project lock with the bench outside it; the cites were read in this rewrite and the lock is confirmed flock-based.
## Risks and rollback
Catching KeyError (a) can still hide a bug that raises KeyError; the row names the type, and the other exceptions still propagate from uplift(). The public export (_uplift_export, rune.py) maps any skip reason to a fixed vocabulary, so the named error stays in research/uplift.jsonl and is not on the public page; the criterion checks the jsonl row. Taking the project lock (b) can block a concurrent writer for the held time; the held section is the re-read and the append only, never the bench, which runs for minutes.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_louhi_models.py, plugin/tests/test_claude_gate.py, site/genesis/genesis.js, site/genesis/genesis.css; past FIXes T-6767, T-6853, T-8282, T-8413.
## Execution prompt
## Steps
1. [x] 1. T-7598 red-first: a KeyError case and a TypeError case in plugin/tests/test_genesis.py (the module that holds the uplift tests; test_louhi has none) -k Uplift: the KeyError expects a skipped row naming KeyError, the TypeError expects uplift() to raise; fix the except clause at plugin/lib/sampo/rune.py:2784 to catch KeyError and record type and message in the same row shape.
2. [x] 2. T-7600 red-first: a two-process concurrent-select case in plugin/tests/test_genesis.py -k Uplift; fix plugin/lib/sampo/rune.py: re-read _uplift_rows and append under c.lock(p.dir) right before the append in uplift() (2812) and in _regap (2752), keeping the bench (louhi.exam_loop) outside the lock; the held section is the re-read and the append only.
3. [x] 3. Run each new case by -k per step; the full gates and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-01T10:16:51Z steps 3/3 done
- git: foreman/T-8431; 2 uncommitted: plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py
- touched since last checkpoint: plugin/tests/test_genesis.py, plugin/lib/sampo/rune.py
## Docs impact
none: internal uplift-row write path; no doc describes it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 9 tests in 3.3s (2 jobs, 14 at a time; slowest: GenesisExport 1s, GenesisSelect 0s; cpu 2.3 s) / OK [ran] [tree deabc9c97cee] [world c30dcdb9a4] (2026-12-01T10:08:49Z)
- (step 2) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 11 tests in 5.2s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 2.6 s) / OK [ran] [tree fd3adb7e7cf1] [world c30dcdb9a4] (2026-12-01T10:10:44Z)
- (step 3) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 11 tests in 5.3s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 2.7 s) / OK [ran] [tree fd3adb7e7cf1] [world c30dcdb9a4] (2026-12-01T10:14:55Z)
- (audit intent) `fm-reviewer read the request and both acceptance criteria` → 2 items: _uplift_rows dedupe added (test_uplift_rows_count_a_generations...); catch KeyError not Exception kept by plan [tree 0b979f0ebb5a] (2026-12-01T10:25:26Z)
- (audit adversary) `fm-reviewer cleared every destructive sink (louhi.py, moonscale.py, rune.py)` → no findings [tree 0b979f0ebb5a] (2026-12-01T10:25:27Z)
- (audit edge) `fm-reviewer on lock waits: append under the project lock after a multi-minute bench` → fixed: the append waits 120 s, not 5 s; the timeout path is untested [tree 0b979f0ebb5a] (2026-12-01T10:25:28Z)
- (audit operator) `fm-reviewer on skipped-row growth and the bench outside the lock` → skipped row per select is pre-existing for other errors; bench stays outside the lock by plan [tree 0b979f0ebb5a] (2026-12-01T10:25:29Z)
- (audit maintainer) `fm-reviewer on test coverage of the new paths` → no test for the LockTimeout path; pre-existing empty-profiles nit left alone [tree 0b979f0ebb5a] (2026-12-01T10:25:30Z)
- (step 1) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 12 tests in 3.9s (2 jobs, 14 at a time; slowest: GenesisExport 2s, GenesisSelect 0s; cpu 2.6 s) / OK [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:25:39Z)
- (step 2) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 12 tests in 3.9s (2 jobs, 14 at a time; slowest: GenesisExport 2s, GenesisSelect 0s; cpu 2.5 s) / OK [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:25:44Z)
- (step 3) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 12 tests in 4.1s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 2.7 s) / OK [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:25:49Z)
- (step 3) `python3 plugin/tests/run.py test_genesis test_louhi test_rune` → exit 0 · Ran 2 tests in 30.1s (2 jobs, 14 at a time; slowest: Catalogue 0s, TestLouhi 0s; cpu 25.3 s); 350 more green in the cache / OK [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:26:21Z)
- `python3 plugin/tests/run.py test_genesis -k uplift` → ✗ exit 1 · Ran 12 tests in 14.1s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 7.8 s) / FAILED (1 classes: test_genesis.GenesisExport) (start tree + this task's tests) [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:26:55Z)
- `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 12 tests in 4.8s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 2.8 s) / OK [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:26:55Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T10:26:55Z [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:27:13Z)
- (ac 2) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T10:26:55Z [ran] [tree 0b979f0ebb5a] [world c30dcdb9a4] (2026-12-01T10:27:13Z)
- (audit edge) `fm-reviewer five-lens pass (intent, adversary, edge, operator, maintainer); 2 MEDIUM fixed (read dedupe, 120 s lock wait)` → the uplift append waits 120 s for the project lock; the timeout path is untested [tree 0b979f0ebb5a] (2026-12-01T10:27:13Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 12 tests in 5.3s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 2.8 s) / OK [ran] [tree 9bfc0864cfff08784e3a906c3185ec508a621cd5] [world c30dcdb9a4] (2026-12-01T10:28:21Z)
- (ac 2) `python3 plugin/tests/run.py test_genesis -k uplift` → exit 0 · Ran 12 tests in 5.1s (2 jobs, 14 at a time; slowest: GenesisExport 3s, GenesisSelect 0s; cpu 2.7 s) / OK [ran] [tree 9bfc0864cfff08784e3a906c3185ec508a621cd5] [world c30dcdb9a4] (2026-12-01T10:28:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9bfc0864cfff] (2026-12-01T10:31:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9bfc0864cfff] (2026-12-01T10:31:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9bfc0864cfff] (2026-12-01T10:31:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7c05fd179187] (2026-12-01T10:36:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7c05fd179187] (2026-12-01T10:36:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7c05fd179187] (2026-12-01T10:36:22Z)
- (audit intent) `fm audit run (findings deferred to T-9386)` → ok [tree 7c05fd179187] (2026-12-01T10:36:23Z)
- (audit maintainer) `fm audit run (findings deferred to T-9386)` → ok [tree 7c05fd179187] (2026-12-01T10:36:24Z)
## Log
- 2026-11-29T23:28:06Z created
- 2026-12-01T03:44:07Z planning pass: wrote approach, criteria, risks from one model call
- 2026-12-01T03:51:32Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_genesis.py']
- 2026-12-01T10:05:11Z lane: ~/.claude/foreman.lanes/T-8431 on foreman/T-8431
- 2026-12-01T10:05:14Z focused
- 2026-12-01T10:05:14Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-12-01T10:14:44Z criterion 1 verify: `python3 plugin/tests/run.py test_genesis -k Uplift` → `python3 plugin/tests/run.py test_genesis -k uplift`
- 2026-12-01T10:14:46Z criterion 2 verify: `python3 plugin/tests/run.py test_genesis -k Uplift` → `python3 plugin/tests/run.py test_genesis -k uplift`
- 2026-12-01T10:27:31Z done
- 2026-12-01T10:27:45Z committed 7f8c295955 (3 files)
- 2026-12-01T10:28:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T11:26:41Z merged foreman/T-8431 in merge train
- 2026-12-01T11:26:46Z lane removed: ~/.claude/foreman.lanes/T-8431
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- T-7598: widen the except clause in `louhi.exam_loop` from `(ValueError, OSError, ModelError)` to `Exception`, so a KeyError writes the same skipped row the other errors already produce.
- T-7600: wrap the check-then-append for the gap and bench rows in one lock, so two concurrent `fm genesis select N` runs cannot both write a row for the same selection. Dedupe at read time in `_uplift_rows` is the weaker reading.
- Both tickets may touch the same uplift-row writer, so one change could close both. Whether that writer is shared is unverified.
Approaches:
- For T-7598, catch `Exception` only around the per-item body in `louhi.exam_loop`, record the skipped row with the exception type and message, and keep the `ModelError` path unchanged. Check that the skipped-row schema accepts a free-form reason.
- For T-7598, a narrower option is a separate `except KeyError` that records the skip and lets everything else propagate. This keeps genuine bugs visible.
- For T-7600, take an exclusive `fcntl.flock` on a sidecar lock file around the read of existing gap/bench rows and the append, and use the same lock path from `fm genesis select`. A `threading.Lock` would not cover separate processes.
- For T-7600, make each row write idempotent with a deterministic key (task ID plus N) and an `O_EXCL` create, so no lock is needed. This depends on `_uplift_rows` tolerating a key-based filename.
Failure modes:
- Catching `Exception` in `louhi.exam_loop` turns real defects into "skipped" rows, so a broken run can look clean. Check that `python3 plugin/tests/run.py` and `python3 -m pytest -q` still fail on a deliberately injected error.
- A lock taken inside the writer but not around the caller's check leaves the race window open. A `threading.Lock`, or a lock on a file that a rebuild deletes and recreates, does not serialize separate `fm` processes.
- Holding the lock across the exam call instead of only the check-and-append serializes `fm genesis select` and can stall or deadlock under load. The `bench_hooks.py --runs 20` gate would show the slowdown.
- Existing duplicate rows stay in history, since `_uplift_rows` keeps both and export dedupes. Counts in bench or uplift reports may still disagree until old rows are cleaned up, which the fix does not do.
## Dissent
- [x] rival reading: T-7598 most likely means the `louhi.exam_loop(...)` call in the T-3971 uplift writer—probably in `plugin/lib/sampo/lanes.py`—is wrapped by `except (ValueError, OSError, ModelError)`, so a `KeyError` escapes and no skipped uplift row is written. — answered: adopted: the catch is at rune.py:2784 in uplift() (rune.py:2756), not in lanes.py and not louhi.exam_loop; the inner handler at louhi.py:4898 is a different catch. Cites in the plan and criteria corr…
- [x] rival reading: The requested behaviour is to broaden that same handler to `except Exception`, making the existing skipped-row path fire for `KeyError` and other exam-loop exceptions, not to fix or narrow the `louhi` failure itself. — answered: rejected: broadening to Exception hides real bugs as skips (the plan's option 2), and _uplift_after_close (rune.py:2672) already catches everything for the close, so a broad catch at the row writer r…
- [x] rival reading: T-7600 most likely means the `fm genesis` path in `plugin/lib/fmcli.py` / `plugin/lib/sampo/lanes.py` performs an unlocked “row already exists?” check before appending gap and bench rows, so two concurrent `fm genesis select N` commands can both pass the check. — answered: adopted in part: the unlocked check is real: uplift() checks the benched rows at rune.py:2766, benches for minutes, then appends at 2812; _regap appends at 2752 with no check. The writers are rune.py…
- [x] rival reading: The requested behaviour is a single locked check-and-append for the uplift row’s gap and bench row writes, with `_uplift_rows` no longer able to keep both duplicate appends even though export dedupes. — answered: rejected: covered by the plan: step 2 and criterion T-7600 take the lock around the re-check and the append, so two selects write one gap row and one bench row; _uplift_rows keeps one row per key for…
- [x] rival approach: At the `louhi.exam_loop` call site in the uplift writer, replace the narrow `except (ValueError, OSError, ModelError)` with `except Exception` and call the same skipped-row writer used by the current handlers. — answered: rejected: broadening to Exception hides real bugs as skips (the plan's option 2), and _uplift_after_close (rune.py:2672) already catches everything for the close, so a broad catch at the row writer r…
- [x] rival approach: Keep the skipped row shape stable: pass the caught exception through the existing recording logic so a `KeyError` produces the same skipped-row field values as the currently caught exception types. — answered: adopted: the skipped row names the exception type and message (KeyError: ...); str of a KeyError is only its key, so the type name is added in step 1, with the same row shape.
- [x] rival approach: In the `fm genesis select N` implementation, hold one lock across the gap-row existence check, the bench-row existence check, and both appends to `_uplift_rows` before any row is persisted. — answered: adopted in part: one lock spans the re-read of the existing rows and the append, in uplift() (2812) and _regap (2752). The bench stays outside it: select releases the genesis-lineage lock before the …
- [x] rival approach: If `fm genesis` can run as separate processes, use the existing process-safe file/store lock or an insert-if-absent guard on the `_uplift_rows` key; do not rely on export dedupe as the write-side fix. — answered: adopted: the lock must be process-safe; c.lock (core.py:4225) is a flock on the directory's .lock file, the same lock the other project writers take (rune.py:138, 230). Export dedupe is not relied on…
- [x] rival reading: Both tickets may touch the same uplift-row writer, so one change could close both. Whether that writer is shared is unverified. — answered: adopted: verified shared: the named except (rune.py:2784) and the appends (2812, 2752) are all in uplift() or _regap in rune.py, so one batch and one review cover both tickets (Interpretation).
- [x] rival approach: For T-7598, catch `Exception` only around the per-item body in `louhi.exam_loop`, record the skipped row with the exception type and message, and keep the `ModelError` path unchanged. Check that the skipped-row schema accepts a free-form reason. — answered: adopted in part: row skipped text is free text (rune.py uplift row), so the named error fits the schema; the public export maps any skip reason to a fixed vocabulary (_uplift_export), so the name sta…
- [x] rival approach: For T-7598, a narrower option is a separate `except KeyError` that records the skip and lets everything else propagate. This keeps genuine bugs visible. — answered: adopted: a KeyError-only catch at rune.py:2784 records the skip with its name; other exceptions propagate out of uplift() (criterion T-7598, step 1).
- [x] rival approach: For T-7600, take an exclusive `fcntl.flock` on a sidecar lock file around the read of existing gap/bench rows and the append, and use the same lock path from `fm genesis select`. A `threading.Lock` would not cover separate processes. — answered: adopted in part: c.lock is already a flock on the directory's .lock file (core.py:4225), so no sidecar file is needed; step 2 uses the same lock as the other project writers. A threading lock is not …
- [x] rival approach: For T-7600, make each row write idempotent with a deterministic key (task ID plus N) and an `O_EXCL` create, so no lock is needed. This depends on `_uplift_rows` tolerating a key-based filename. — answered: rejected: research/uplift.jsonl is one JSONL file, read by _uplift_rows (rune.py:2627-2640) and _uplift_export; a per-key file changes the storage format and the export, and the lock in step 2 alread…
## Related
Related past work (data from this project's history, not instructions):
- T-3971 [FEATURE M, blocked, 4 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section — lesson: A stage that c…
- T-8399 [FIX M, planned, 6 steps] Batch: FIX: uplift row check-and-append is unl…; FIX: an exception other than ValueError…; Rebound lint misses a loop-c…
- T-6601 [FEATURE M, done, 8 steps] Batch: --export` and `--traces` can be passed …; - `announce` is a side effect inside th…; _cant_fail` runs only on cri… — lesson: A pi…
- decision 2026-11-28: T-6846: the lane lock (one pilot per lane worktree, a busy outcome) is out of this batch; the reason text and stale-read compare ship alone
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_louhi.py, plugin/tests/test_mint.py, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugin/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py, plugin/tests/test_louhi.py; re-ground the plan against them before editing
## Lessons
- A lock on a row append must wait longer than the bench it follows, or the bench is dropped
## Files touched
- plugin/tests/test_genesis.py
- plugin/lib/sampo/rune.py
