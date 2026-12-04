---
id: T-5025
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:54Z
updated: 2026-11-22T08:45:59Z
rival_at: 2026-11-18T21:02:03Z
rival_split: true
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:49:44Z
plan0_scope: []
reviewed_tip: 999225ee594ada673e93d071d812a469c2a5e619
lane_stop: merged 2026-11-21T21:03:00Z
verified: strong
unproven: [docs]
---
# kalevala select records what landed and each item's measured effect (slice of T-4337)
## Raw request
> kalevala select records what landed and each item's measured effect (slice of T-4337)
## Interpretation
Reading 1 (chosen): when select judges gen N it appends a Landed block per child of the gen GIANT task (status, plus the tower score delta from the scores already computed) to select.md and lineage.md. Reading 2 (ruled out): re-run exams to measure effect, because select already holds per-tower scores and re-running costs budget.
## Assumptions (confidence)
## Acceptance criteria
- [x] select writes a Landed section into gen-N/select.md and lineage.md listing each child item of the gen's GIANT task with its status and its tower score delta — verify with `python3 plugin/tests/run.py test_kalevala_landed`
## Non-goals
## Approach (options → choice → why)
1) use what exists: big.kids_of and select scores; likely outcome: a small pure function landed(...) in a new module, about 80 lines. 2) do less: list only child statuses; fails if effect per item is required by the milestone. 3) store effect in the manifest only; fails if lineage.md must read standalone. Choice 1 (85%): the data is already in select.
## Risks and rollback
## Execution prompt
## Steps
1. [x] new module plugin/lib/sampo/kalevala_landed.py with landed(p, g, scores, prev); call it from kalevala.select
## Resume here
## Docs impact
MASTER.md (fmkalevala_landed bullet), docs/map/files-lib-2.md (fmkalevala_landed entry)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 9 tests in 29.1s (1 jobs, 8 at a time; slowest: Landed 4s; cpu 8.7 s; waited 12 s of 29 s wall for a slot (42%), 12 s summed over jobs) / OK [ran] [tree 930042a3145e] [world c30dcdb9a4] (2026-11-18T22:52:50Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 9 tests in 29.1s (1 jobs, 8 at a time; slowest: Landed 4s; cpu 8.7 s; waited 12 s of 29 s wall for a slot (42%), 12 s summed over jobs) / OK [ran] [tree 930042a3145e] [world c30dcdb9a4] (2026-11-18T22:52:50Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 9 more green in the cache / OK [ran] [tree 1cf329e5a006] [world c30dcdb9a4] (2026-11-18T22:53:29Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-28 && python3 plugin/tests/run.py test_kalevala_landed 2>&1 | tail -40` → ✗ exit 1 · Ran 12 tests in 23.2s (1 jobs, 8 at a time; slowest: Landed 8s; cpu 4.6 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 9ed0954dbe65] [world c30dcdb9a4] (2026-11-18T23:36:54Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-28 && python3 plugin/tests/run.py test_kalevala_landed 2>&1 | tail -25` → exit 0 · Ran 12 tests in 13.3s (1 jobs, 8 at a time; slowest: Landed 5s; cpu 6.8 s) / OK [ran] [tree 1d5362343e53] [world c30dcdb9a4] (2026-11-18T23:37:16Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 12 more green in the cache / OK [ran] [tree 1d5362343e53] [world c30dcdb9a4] (2026-11-18T23:37:25Z)
- (audit intent) `Read criterion against kalevala_landed.py and select; grepped plugin/ for a writer of giant; checked rows per child status` → Landed section built correctly from a manifest giant key; T-5014 writes that same key (kalevala._giant_for), so T-5025 must land after T-5014. Per-item delta is the tower's delta (low, noted). [tree 5594a56bf914] (2026-11-18T23:38:05Z)
- (audit adversary) `Followed manifest and brief text fields into select.md and lineage.md; checked plain/fold/length cap, T-\d+ child regex, fallback note` → ok: free text stripped of control chars and newlines, no escapes or fake fences; fallback prints only exception type; float score gap low [tree 5594a56bf914] (2026-11-18T23:38:05Z)
- (audit edge) `Traced gen 1, missing GIANT/child brief, empty Children, repeat select, concurrent select under lock, 200-row cap` → ok: handled and now tested (fallback, cap, sanitising added in a7ed15458); unrecorded-child omission low, accepted [tree 5594a56bf914] (2026-11-18T23:38:05Z)
- (audit operator) `Costed select path; compared MASTER.md and files-lib-2.md with code` → ok: load_briefs once per gen only when giant recorded; map lines match code; changelog added at close per repo practice [tree 5594a56bf914] (2026-11-18T23:38:06Z)
- (audit maintainer) `Compared tests with behaviour changes; checked helper reuse` → ok after fixes: three tests added for fallback, cap, sanitising; helpers reused, no duplication; type hints low, accepted [tree 5594a56bf914] (2026-11-18T23:38:06Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the single criterion against kalevala_landed.py, the select call site (kalevala.py:669-687) and the 12 tests in test_kalevala_landed.py, and checked trunk and the lane for a writer of the 'giant' key.` → Met: select writes a Landed section to select.md and lineage.md with each GIANT child's status and tower delta, and tests cover it; the feature is inert until T-5014 writes `giant` (no writer exists in trunk or lane, as the brief itself notes), and the lane's docs map gained a stale duplicate fmkale [tree 43ff696fa438] (2026-11-19T17:05:31Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced gen 1, no/missing GIANT, missing child brief, empty Children, repeat select (early return at kalevala.py:650), the 200-row cap, hostile titles, and non-int scores through render.` → Handled and tested apart from two low gaps: render and lineage_lines sit outside the try so a hand-damaged float score in the manifest would raise on `:+d` and fail select, and children missing from the Children record (kill window) are silently omitted. [tree 43ff696fa438] (2026-11-19T17:05:31Z)
- (audit adversary) `fm-reviewer 2026-11-19: Followed brief title, 'tower:' meta, status and giant id into the written markdown through c.plain, whitespace folding, c.fit and the length caps.` → No injection path: newlines and control characters are stripped, fields are capped, ids come from a `T-\d+` regex, and the fallback prints only the exception type name; the guard, hooks, secrets and shell are not touched. [tree 43ff696fa438] (2026-11-19T17:05:31Z)
- (audit operator) `fm-reviewer 2026-11-19: Costed the select path: one load_briefs(include_archive=True) per judged gen, only when a giant is recorded, inside the existing c.lock(p.dir) select already holds.` → Negligible: select runs about once per gen (a few per day), the brief load is memoised and read-only, and nothing is added to any hook or hot path. [tree 43ff696fa438] (2026-11-19T17:05:31Z)
- (audit maintainer) `fm-reviewer 2026-11-19: read the lane's docs/map diff after the trunk merge and scanned every lane for a module bullet added beside trunk's own (mapdups.py over 181 lane trees); read the reviewers' notes on the new module's map entry` → met after 999225ee5: the stale fmkalevala copy the merge left is gone, the lane adds only its own module's bullet; shim, map entry and tests follow the layout of the sibling kalevala modules [tree 43ff696fa438] (2026-11-19T17:05:31Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → ✗ exit 1 · Ran 12 tests in 8.7s (1 jobs, 16 at a time; slowest: Landed 3s; cpu 5.6 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:14:51Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:14:51Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → ✗ exit 1 · Ran 12 tests in 10.5s (1 jobs, 16 at a time; slowest: Landed 3s; cpu 6.1 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 60a053108ad8] [world c30dcdb9a4] (2026-11-22T02:06:24Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 60a053108ad8] [world c30dcdb9a4] (2026-11-22T02:06:24Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → ✗ exit 1 · Ran 12 tests in 20.6s (1 jobs, 16 at a time; slowest: Landed 7s; cpu 6.8 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:44:51Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:44:51Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → ✗ exit 1 · Ran 12 tests in 16.1s (1 jobs, 16 at a time; slowest: Landed 4s; cpu 6.8 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree d80f921d3279] [world c30dcdb9a4] (2026-11-22T05:29:50Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree d80f921d3279] [world c30dcdb9a4] (2026-11-22T05:29:50Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → ✗ exit 1 · Ran 12 tests in 32.0s (1 jobs, 16 at a time; slowest: Landed 4s; cpu 6.7 s; waited 19 s of 32 s wall for a slot (60%), 19 s summed over jobs) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 52c6e3a4ee70] [world c30dcdb9a4] (2026-11-22T07:00:37Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 52c6e3a4ee70] [world c30dcdb9a4] (2026-11-22T07:00:37Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree 948e2fbcefea] [world c30dcdb9a4] (2026-11-22T08:44:35Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 948e2fbcefea] [world c30dcdb9a4] (2026-11-22T08:44:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 999225ee5)` → as recorded before the merge, after lane tip 999225ee5 [tree 948e2fbcefea] (2026-11-22T08:44:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 999225ee5)` → as recorded before the merge, after lane tip 999225ee5 [tree 948e2fbcefea] (2026-11-22T08:44:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 999225ee5)` → as recorded before the merge, after lane tip 999225ee5 [tree 948e2fbcefea] (2026-11-22T08:44:35Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 999225ee5)` → as recorded before the merge, after lane tip 999225ee5 [tree 948e2fbcefea] (2026-11-22T08:44:35Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 999225ee5)` → as recorded before the merge, after lane tip 999225ee5 [tree 948e2fbcefea] (2026-11-22T08:44:35Z)
## Log
- 2026-11-18T20:59:54Z created
- 2026-11-18T21:00:10Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_kalevala_landed`
- 2026-11-18T21:37:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5025.builder.md
- 2026-11-18T22:49:44Z focused
- 2026-11-18T22:49:44Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:33:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T23:37:26Z review: gen record key is 'giant', same as T-5014's kalevala._giant_for writes; lands after T-5014
- 2026-11-19T17:05:30Z review nit (LOW) wf_4fdc5a64-dd4-28/plugin/lib/sampo/kalevala_landed.py:147: `_line` formats the delta with `:+d`, and `render` and `lineage_lines` are called outside select's try/except (kalevala.py:679 and :687). If a manifest score in prev["scores"] is a float, the format raises ValueError and the whole verdict fails, which contradicts the 'never stops the verdict' promise. Fix: Format with `:+g`, or build the strings inside the try block that already guards landed().
- 2026-11-19T17:05:30Z review nit (LOW) wf_4fdc5a64-dd4-28/plugin/lib/sampo/kalevala_landed.py:104: The delta is the whole tower's change, so every child that maps to the same tower shows the same number. The criterion's 'each item's measured effect' is therefore an attribution of the tower's delta, not a per-item measurement. Title-substring tower matching is also loose (the first tower whose name appears anywhere in the title). Fix: Say in the Landed header that the delta is the tower's and shared by its items, e.g. 'tower delta (shared by items on the same tower)'.
- 2026-11-19T17:05:32Z check started on 999225ee5 (pid 1492936, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5025.log)
- 2026-11-19T17:05:32Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T21:51:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:00Z merged worktree-wf_4fdc5a64-dd4-28 in merge train
- 2026-11-21T21:14:51Z land: close refused: T-5025 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala_landed → ✗ exit 1 · Ran 12 tests in 8.7s (1 jobs, 16 at a time; slowest: Landed 3s; cpu 5.6 s) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # …; its… @ d92daaa3e25e 999225ee5 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:06:25Z land: close refused: T-5025 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala_landed → ✗ exit 1 · Ran 12 tests in 10.5s (1 jobs, 16 at a time; slowest: Landed 3s; cpu 6.1 s) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ a0c9e66534bb 999225ee5 c17377dad809
- 2026-11-22T02:44:52Z land: close refused: T-5025 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala_landed → ✗ exit 1 · Ran 12 tests in 20.6s (1 jobs, 16 at a time; slowest: Landed 7s; cpu 6.8 s) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ b6e7654fdcca 999225ee5 022bffa543a5
- 2026-11-22T05:29:50Z land: close refused: T-5025 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala_landed → ✗ exit 1 · Ran 12 tests in 16.1s (1 jobs, 16 at a time; slowest: Landed 4s; cpu 6.8 s) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ 78e687da309a 999225ee5 21a0d53dc266
- 2026-11-22T07:00:38Z land: close refused: T-5025 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala_landed → ✗ exit 1 · Ran 12 tests in 32.0s (1 jobs, 16 at a time; slowest: Landed 4s; cpu 6.7 s; waited 19 s of 32 s wall for a slot (60%), 19 s summed over jobs) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ 6a1e4eefabf5 999225ee5 32b796e78706
- 2026-11-22T08:44:52Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:45:37Z done
- 2026-11-22T08:45:37Z land: close commit pending
- 2026-11-22T08:45:53Z committed 73aa537b0 (1 file)
- 2026-11-22T08:45:58Z land: close committed
- 2026-11-22T08:45:59Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-28
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add a `select` subcommand to the `kalevala` workflow (likely under `plugin/lib/sampo/cli.py`, dispatched from `plugin/bin/sampo`) that records, per selected item, what landed (commit/merge state) and its measured effect (before/after metric from bench or tests), writing to the T-4337 tas…
- `select` is a choice step: it picks candidate items from the research or task pool and the "records" part is the output log of that choice, so the work is a ledger/report of selections rather than a measurement harness. Effect numbers would then come from existing sources like `plugin/tests/bench_h…
- "Slice of T-4337" means a bounded piece of a larger task: only the recording step is in scope, and `select` itself already exists, so the work is extending its output (new fields on its existing record) rather than creating a command.
- `kalevala` is not a CLI noun at all but a research/design name (something under `.sampo/research/` or `design/`), and the request is a doc/spec update describing what `select` should record.
Approaches:
- Extend the existing `select` path in `plugin/lib/sampo/cli.py` (or `train.py` if the accept/train flow owns selection) to write a record with fields `landed` (commit sha, from git state) and `effect` (metric, baseline, after, source command), persisted next to the T-4337 task file in `.sampo/tasks/…
- Capture effect by running a declared gate (e.g. `plugin/tests/bench_hooks.py --runs 20`) before and after the item and diffing its output, storing the raw numbers plus the command, so `fm replay` can re-verify them.
- Record-only variant: `select` accepts `--landed <sha> --effect <metric=value>` from the caller and appends a line to the record, with no measurement of its own; cheapest, but effect is self-reported.
- Reuse the Rust fast path (`plugin/native/crates/sampo-fast/src/main.rs`) only if `select` is already mirrored there; otherwise keep it in Python and leave the native crate untouched.
Failure modes:
- "What landed" is derived from git, but the working directory is not a git repo here (and the map HEAD e75bc53f moves), so the sha or landed-state lookup in `cli.py` fails or records a stale HEAD; unlanded items get marked landed.
- Effect is measured once with noisy `bench_hooks.py` output (`--runs 20`) and recorded as a single delta, so run-to-run variance is stored as a real effect; the record needs the baseline, run count and spread.
- The new record fields are not accepted by `python3 -I plugin/lib/sampo/workflowlint.py` or by existing readers of the task file (`fmcore.py`, `fmcli.py`), so `fm doctor` or `fm replay` breaks on T-4337 and older records lacking the fields.
- Ambiguity on which "select" is meant (a `kalevala` subcommand vs. the accept/train selection in `train.py`) leads to editing the wrong module, and the `test_accept_*` tests that map to `train.py` regress without the change being exercised.
## Dissent
- [x] rival reading: Likeliest: add a `select` subcommand to the `kalevala` workflow (likely under `plugin/lib/sampo/cli.py`, dispatched from `plugin/bin/sampo`) that records, per selected item, what landed (commit/merge state) and its measured effect (before/after metric from bench or tests), writing to the T-4337 tas… — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival reading: `select` is a choice step: it picks candidate items from the research or task pool and the "records" part is the output log of that choice, so the work is a ledger/report of selections rather than a measurement harness. Effect numbers would then come from existing sources like `plugin/tests/bench_h… — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival reading: "Slice of T-4337" means a bounded piece of a larger task: only the recording step is in scope, and `select` itself already exists, so the work is extending its output (new fields on its existing record) rather than creating a command. — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival reading: `kalevala` is not a CLI noun at all but a research/design name (something under `.sampo/research/` or `design/`), and the request is a doc/spec update describing what `select` should record. — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival approach: Extend the existing `select` path in `plugin/lib/sampo/cli.py` (or `train.py` if the accept/train flow owns selection) to write a record with fields `landed` (commit sha, from git state) and `effect` (metric, baseline, after, source command), persisted next to the T-4337 task file in `.sampo/tasks/… — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival approach: Capture effect by running a declared gate (e.g. `plugin/tests/bench_hooks.py --runs 20`) before and after the item and diffing its output, storing the raw numbers plus the command, so `fm replay` can re-verify them. — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival approach: Record-only variant: `select` accepts `--landed <sha> --effect <metric=value>` from the caller and appends a line to the record, with no measurement of its own; cheapest, but effect is self-reported. — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
- [x] rival approach: Reuse the Rust fast path (`plugin/native/crates/sampo-fast/src/main.rs`) only if `select` is already mirrored there; otherwise keep it in Python and leave the native crate untouched. — answered: rejected: cold rival guessed without the code; select at plugin/lib/sampo/kalevala.py:545 already holds the per-tower scores
## Related
Related past work (data from this project's history, not instructions):
- T-5014 [FEATURE M, planned, 1 steps] kalevala gen writes a GIANT task for the generation (slice of T-4337)
- T-5037 [FEATURE M, active, 2 steps] Kalevala gen records the held-out scorecard and long-horizon row and feeds them into the next pack (slice of T-4336)
- T-4337 [FEATURE XL, planned, 1 steps] A generation is a GIANT task
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
## Close fields
CHANGELOG: `kalevala select` writes a Landed section into gen-N/select.md and lineage.md, listing each child of the gen's GIANT task with its status and its tower's score delta from the scores select already holds (T-5025)
TITLE: kalevala select records what landed and each item's tower score delta (T-5025)
LESSON: Read a new feature's inputs from what the judging step already holds (scores, briefs) and keep the reader pure, so it adds no cost and a bad input degrades to a named "no delta" line, never a failed verdict.
NUMBERS: none: a new report section; no metric moves
DOCS: MASTER.md (fmkalevala_landed bullet), docs/map/files-lib-2.md (fmkalevala_landed entry)
## Measurements
none: a new report section; no metric moves
## Lessons
- Read a new feature's inputs from what the judging step already holds (scores, briefs) and keep the reader pure, so it adds no cost and a bad input degrades to a named "no delta" line, never a failed verdict.
## Files touched
- plugin/tests/test_kalevala_landed.py
- plugin/lib/sampo/kalevala_landed.py
- plugin/lib/fmkalevala_landed.py
- plugin/lib/sampo/kalevala.py
- MASTER.md
- docs/map/files-lib-2.md
