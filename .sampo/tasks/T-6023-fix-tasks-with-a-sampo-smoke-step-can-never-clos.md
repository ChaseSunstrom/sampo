---
id: T-6023
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns.py]
depends_on: []
source: discovered
created: 2026-11-22T22:54:22Z
updated: 2026-11-23T00:33:27Z
asked: derived
builder_model: sonnet
base: 3b117b65bfcea407ce55c8543cb9bd403797771a
base_tree: 4fd247fbc68b4dc11441ab3a4b57e09d07351064
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-22T23:36:30Z
plan0_scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns.py]
pilot_for: 2026-11-22T23:57:46Z
review_tree: 089e47cf16d8
pilot_done_for: 2026-11-22T23:57:46Z
pilot_done_tip: 6227f76df29629ceac10420164c3e894e35ee4d6
pilot_outcome: exception
builder_returned: 2026-11-22T23:57:46Z
reviewed_tip: 6227f76df29629ceac10420164c3e894e35ee4d6
ptier: small
ptier_why: claimed S
accepted_tip: 6227f76df29629ceac10420164c3e894e35ee4d6
accepted_at: 1795391886.3
lane_stop: merged 2026-11-23T00:10:24Z
verified: strong
---
# FIX: tasks with a 'sampo smoke' step can never close in a repo with no smoke target set:…
## Raw request
> FIX: tasks with a 'sampo smoke' step can never close in a repo with no smoke target set: the step's evidence fails with 'nothing to check yet: fm smoke set …' (T-3105, T-3731 left for a hand close at 16:53; 110 such lines in land.log): either the planner stops adding a smoke step where no target is configured, or sampo smoke with no target records a neutral skip that the close accepts, and the existing tasks' smoke steps are repaired
## Interpretation
concerns.py's surface rule (lines ~1235 and ~1264) tells a builder to record `sampo task evidence ID --step N --run "sampo smoke"` for a step that touches what the user looks at; in a project with no smoke target (meta smoke empty), smoke.py:174 exits 1 with 'nothing to check yet', so the step's evidence is a recorded failure and the close can never pass: T-3105, T-3731 and T-3739 were left for a hand close at 17:35 (110 such lines in land.log). Reading 1 (chosen): the advice and the planner must name a surface command that works in this project: sampo smoke only when a smoke target is set, else the surface's own command (the verb's CLI run, sampo shot URL for a served page, the TUI/mod's own run), and the three stuck tasks are re-evidenced. Reading 2: make `sampo smoke` with no target exit 0; ruled out, a check that checks nothing would pass every surface step silently.
## Assumptions (confidence)
## Acceptance criteria
- [x] in a project with no smoke target, the surface-evidence advice and every step writer name a surface command that runs here (never `sampo smoke`), and with a target set they name sampo smoke; a walker test lists every writer of a 'sampo smoke' step or advice — verify with `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: concerns.py already classifies surface commands (line ~1149: sampo smoke or shot, curl, a surface command); make its how-to text pick by project: when c.read_meta(p)['smoke'] has a target, name sampo smoke; otherwise name the surface command for the touched files (CLI verb run for plugin/lib/sampo cli paths, sampo shot <url> for site/ or a served page, the mod's own run for mods/), never a command that cannot run here. Also the planner/intake step templates that write 'sampo smoke' (grep every writer) follow the same rule. Test: a project without a smoke target gets advice naming a runnable surface command; with one, sampo smoke. 2) Auto-set a smoke cmd target per project at init. fails if: no single command fits every surface. 3) Do less: only change the advice text. fails if: existing planned tasks keep their smoke steps (6 open). Choice 1 (75%), plus repairing the 6 open tasks' steps and re-evidencing T-3105/T-3731/T-3739 with a real surface run each.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: advice for a no-target project and for a target project; walker over every writer of 'sampo smoke' advice or steps
2. [x] make concerns.py's how-to and the step writers pick the runnable surface command
3. [x] repair: list the open tasks whose steps say sampo smoke in this project (sampo task step ID edit or a log line naming the surface command) and record the change in the brief; T-3105/T-3731/T-3739 get a note naming the surface command to re-run for their close
## Resume here
## Docs impact
none: no doc names the advice text
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 9.0s (1 jobs, 16 at a time; slowest: SurfaceEvidence 2s; cpu 6.4 s) / FAILED (1 classes: test_concerns.SurfaceEvidence) [ran] [tree 2d5acea29f2d] [world c30dcdb9a4] (2026-11-22T23:38:29Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 6.8s (1 jobs, 16 at a time; slowest: SurfaceEvidence 3s; cpu 3.4 s) / FAILED (1 classes: test_concerns.SurfaceEvidence) [ran] [tree e705b4368f0f] [world c30dcdb9a4] (2026-11-22T23:38:40Z)
- (step 1) `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → exit 0 · Ran 8 tests in 4.0s (1 jobs, 16 at a time; slowest: SurfaceEvidence 3s; cpu 3.4 s) / OK [ran] [tree 71a64f02b716] [world c30dcdb9a4] (2026-11-22T23:40:26Z)
- `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → ✗ exit 1 · Ran 8 tests in 8.2s (1 jobs, 16 at a time; slowest: SurfaceEvidence 2s; cpu 7.0 s) / FAILED (1 classes: test_concerns.SurfaceEvidence) (start tree + this task's tests) [ran] [tree 71a64f02b716] [world c30dcdb9a4] (2026-11-22T23:40:40Z)
- `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → exit 0 · Ran 8 tests in 3.9s (1 jobs, 16 at a time; slowest: SurfaceEvidence 3s; cpu 3.4 s) / OK [ran] [tree 71a64f02b716] [world c30dcdb9a4] (2026-11-22T23:40:40Z)
- (step 2) `python3 plugin/tests/run.py test_concerns_seen test_concerns_repeat test_concerns -k Seen -k Gate -k SurfaceEvidence` → exit 0 · Ran 36 tests in 4.3s (3 jobs, 16 at a time; slowest: SurfaceEvidence 3s, Seen 2s, Gate 1s; cpu 6.3 s) / OK [ran] [tree 71a64f02b716] [world c30dcdb9a4] (2026-11-22T23:40:47Z)
- (step 3) `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → exit 0 · Ran 8 tests in 4.1s (1 jobs, 16 at a time; slowest: SurfaceEvidence 3s; cpu 3.5 s) / OK [ran] [tree 71a64f02b716] [world c30dcdb9a4] (2026-11-22T23:41:27Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|Assertion)" -A8 | head -40` → exit 0 · Ran 12 tests in 6.4s (1 jobs, 16 at a time; slowest: SurfaceEvidence 5s; cpu 4.7 s) / OK [ran] [tree 089e47cf16d8] [world c30dcdb9a4] (2026-11-22T23:56:07Z)
- `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → ✗ exit 1 · Ran 12 tests in 11.4s (1 jobs, 16 at a time; slowest: SurfaceEvidence 2s; cpu 7.2 s) / FAILED (1 classes: test_concerns.SurfaceEvidence) (start tree + this task's tests) [ran] [tree 089e47cf16d8] [world c30dcdb9a4] (2026-11-22T23:56:29Z)
- `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → exit 0 · Ran 12 tests in 6.2s (1 jobs, 16 at a time; slowest: SurfaceEvidence 5s; cpu 4.6 s) / OK [ran] [tree 089e47cf16d8] [world c30dcdb9a4] (2026-11-22T23:56:29Z)
- (step 2) `python3 plugin/tests/run.py test_smoke test_docs test_left_out test_concerns_seen test_concerns_repeat` → exit 0 · Ran 127 tests in 61.3s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Seen 3s; cpu 42.2 s; waited 41 s of 61 s wall for a slot (66%), 392 s summed over jobs); 92 more green in the cache / OK [ran] [tree 089e47cf16d8] [world c30dcdb9a4] (2026-11-22T23:57:32Z)
- (audit intent) `headless audit run (sonnet: intent, adversary) + self lens tail + one builder fix round 6227f76df` → advice names sampo smoke only with a target, else sampo shot URL or the project's own command; walker over writers; with-target tests shown [tree 089e47cf16d8] (2026-11-22T23:58:04Z)
- (audit adversary) `headless audit run (sonnet: intent, adversary) + self lens tail + one builder fix round 6227f76df` → surface_commands smoke entries filtered without a target; has_target fails closed; project commands shlex-quoted, control chars skipped; smoke set refuses empty cmd/no-host url [tree 089e47cf16d8] (2026-11-22T23:58:05Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns -k SurfaceEvidence` → exit 0 · Ran 12 tests in 7.1s (1 jobs, 16 at a time; slowest: SurfaceEvidence 5s; cpu 4.8 s) / OK [ran] [tree e3e08150aac9] [world c30dcdb9a4] (2026-11-23T00:12:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6227f76df)` → as recorded before the merge, after lane tip 6227f76df [tree e3e08150aac9] (2026-11-23T00:12:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6227f76df)` → as recorded before the merge, after lane tip 6227f76df [tree e3e08150aac9] (2026-11-23T00:12:51Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6227f76df)` → as recorded before the merge, after lane tip 6227f76df [tree e3e08150aac9] (2026-11-23T00:12:51Z)
## Log
- 2026-11-22T22:54:22Z created
- 2026-11-22T23:36:18Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/tests/test_concerns.py']
- 2026-11-22T23:36:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6023.builder.md
- 2026-11-22T23:36:30Z focused
- 2026-11-22T23:36:30Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-22T23:41:22Z repair list for the main thread (builder contract bars touching another task): open tasks whose steps say sampo smoke here: T-5444 step 2 (the repeat-concern step, written before this fix): run sampo task step T-5444 edit 2 'Look at the real surface first (K-857D81): open the real thing the user looks at (the kith session) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything'; T-3105 step 3, T-3731 step 4, T-3739 step 5 (hand-close): re-run the step's evidence as sampo task evidence ID --step N --run 'sampo shot URL' (the live Board page) or curl URL, then close
- 2026-11-22T23:42:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T23:44:17Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ...("run")`, and `http` with a `url`), or reject an empty `cmd` in `smoke set`. ## self: changes needed))
- 2026-11-22T23:57:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T23:59:36Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ...*file:** plugin/lib/sampo/hooks.py - **line:** 7948 - **verdict:** PLAUSIBLE ## self: changes needed))
- 2026-11-23T00:10:24Z merged worktree-agent-a2cd873b5888b9daf in merge train
- 2026-11-23T00:12:34Z scope: widened by the lane diff reviewed and merged at tip 6227f76df (land)
- 2026-11-23T00:13:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:13:06Z done
- 2026-11-23T00:13:06Z land: close commit pending
- 2026-11-23T00:33:26Z committed 014c5f080 (1 file)
- 2026-11-23T00:33:27Z land: close committed
- 2026-11-23T00:33:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2cd873b5888b9daf
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5716 [PERFORMANCE M, planned, 3 steps] Gate ledger: each gate's cost and catches by process tier
- T-5584 [FEATURE M, planned, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- start here (files T-4951 touched): plugin/tests/test_hooks.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py
## Close fields
CHANGELOG: A step or refusal that asks for surface evidence names sampo smoke only in a project with a smoke target, else sampo shot URL (or the project's own surface command), so a task can close where sampo smoke has nothing to check (T-6023).
TITLE: Surface-evidence advice names sampo smoke only where a smoke target is set (T-6023)
LESSON: advice that tells a builder to run a command must be built from what runs in this project, and a walker over the command's literals keeps a new writer from skipping that.
NUMBERS: none: advice text, no measured quantity
DOCS: none: no doc names the advice text
WHY-NOT-CAUGHT: no test ran the surface advice in a project without a smoke target; the walker test now lists every writer of sampo smoke advice
LENSES: cost: two read_meta calls per advice line x a few gap refusals per close x ~100 agents, negligible; error: smoke_target fails closed (a bad or off meta means no target, so the runnable shot command is named); races: none, meta is read at call time and a target set mid-run only changes the next message; test: SurfaceEvidence.test_no_target_no_writer_names_sampo_smoke_and_each_names_a_surface_command_that_runs fails on the start tree; input: meta surface_commands entries containing a double quote are skipped, so no unquoted shell text is emitted.
## Measurements
none: advice text, no measured quantity
## Why not caught
no test ran the surface advice in a project without a smoke target; the walker test now lists every writer of sampo smoke advice
## Lessons
- advice that tells a builder to run a command must be built from what runs in this project, and a walker over the command's literals keeps a new writer from skipping that.
## Files touched
- plugin/tests/test_concerns.py
- plugin/lib/sampo/concerns.py
- plugin/tests/test_concerns_repeat.py
- plugin/tests/test_concerns_seen.py
- .fm-scratch/find_smoke.py
- plugin/tests/test_smoke.py
- plugin/lib/sampo/smoke.py
