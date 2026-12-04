---
id: T-8409
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_guard_hardening.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/dataproof.py, plugin/tests/test_dataproof.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:42Z
updated: 2026-12-01T05:50:19Z
asked: derived
batch: [T-7276, T-7452, T-7453, T-7454, T-7691, T-7733, T-7747, T-7809]
inferred_deps: [T-6626, T-7678]
inferred_why: T-6626: named in its request; T-7678: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:33:44Z
rival_split: true
---
# Batch: - Replace the fixed skip list with a pe…; Guard: a briefed session's from-import …; Guard: with no Landlock or c…
## Raw request
> T-7276: - Replace the fixed skip list with a per-directory cap (the real defect class)
> (noticed by an agent; research T-7188-review)
> T-7452: Guard: a briefed session's from-import writer (from os import remove) aimed at a computed path is judged only by scope; the level-2 refusal applies only with no task focused (found by the T-6626 audit, pre-existing design)
> (a follow-up captured on T-6626)
> T-7453: Guard: with no Landlock or confinement, unconfined sessions skip _CONFINED_WRITE_API, so os.symlink, os.makedirs and os.chmod into the state folder pass (fmguard.py:7184-7186; pre-existing, found by the T-6626 audit)
> (a follow-up captured on T-6626)
> T-7454: - Unconfined sessions skip the `_CONFINED_WRITE_API` list (fmguard.py:7184-7186), so `os.symlink`, `os.makedirs` and `os.chmod` into the state folder pass. This predates the diff; it needs its own ta…
> (noticed by an agent; research T-6626-review)
> T-7691: - The tests.md skip/xfail flagged WEAKENED? needs a look
> (noticed by an agent; research T-7678-review)
> T-7733: - Add tests for a Glob denial with a pattern, a `permission_denials: true` envelope, and a non-embedded state file inside the lane
> (noticed by an agent; research T-7730-review)
> T-7747: - The false "a busy lock leaves the brief as it was" comment
> (noticed by an agent; research T-7740-review)
> T-7809: - One constant for the manual and runner recovery caps
> (noticed by an agent; research T-7797-review)
## Interpretation
Eight small follow-ups from review notes. Guard: (a) T-7452: a briefed session's from-import writer (from os import remove) aimed at a computed state path is judged only by scope; the level-2 refusal applies only with no task focused (plugin/lib/fmguard.py:7447, the ctx.unbriefed gate on _computed_path_write). The from-import is resolved through the existing alias map (fmguard.py:5831) so it reaches the same judgement as the attribute form. (b) T-7453 and T-7454 are one defect: unconfined sessions skip _CONFINED_WRITE_API (fmguard.py:7449, the getattr(ctx, confine) early-exit; the list is defined at 3808), so os.symlink, os.makedirs and os.chmod into the state folder pass. Audit and recovery: (c) T-7691: the tests.md skip and xfail WEAKENED? flag needs a look (cli.py:10123-10156). (d) T-7733: no test for a Glob denial with a pattern, a permission_denials envelope, or a non-embedded state file inside the lane (test_lanepilot_fix). (e) T-7809: the manual and runner recovery caps are two numbers; make one constant (lanes.py RECOVERIES_MAX 1661 and serve.py resume cap). Smaller: (f) T-7276: a fixed skip list (plugin/lib/sampo/dataproof.py SKIP_DIRS, line 20, read at line 43) should become a per-directory cap. (g) T-7747: a comment says a busy lock leaves the brief as it was, which is false; fix the comment. Reading 1 (chosen): one batch, one gate run, one review; the guard pair is one fix. Reading 2 (ruled out): leave (b) for a separate guard task; ruled out because (a) and (b) share the same write-API list and one review should cover both.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7452, T-7453 and T-7454: a from-import writer aimed at a computed state path is refused for briefed and focused sessions, and os.symlink, os.makedirs and os.chmod into the state folder are refused for an unconfined session — verify with `python3 plugin/tests/run.py test_guard_writer_index test_guard_hardening -k Confined`
- [ ] T-7691 and T-7733: the WEAKENED? flag covers an added skip or xfail, and a Glob denial with a pattern voids nothing outside the lane — verify with `python3 plugin/tests/run.py test_audit test_lanepilot_fix -k Weakened -k GlobDenial`
- [ ] T-7809 and T-7276: the manual and runner recovery caps read one constant, and a skipped directory is capped rather than dropped by a fixed list, with a directory under the cap giving the same output as today — verify with `python3 plugin/tests/run.py test_serve test_dataproof`
- [ ] T-7747: the busy-lock comment matches what a busy lock does, and no test regresses — verify with `python3 plugin/tests/run.py test_lanes -k BusyLock`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add the from-import writer and the unconfined write names to the existing write-API lists in fmguard.py (the unconfined early-exit at 7449 narrowed so _CONFINED_WRITE_API runs for an unconfined session whenever the command names the state folder; the level-2 gate at 7447 widened so a briefed session's computed state-folder write is refused too), and add each missing case to the owning test module (test_guard_writer_index, test_guard_hardening, test_audit, test_lanepilot_fix); fails if: a list has no owner for a name, then the name goes beside the nearest entry with a test. 2. rewrite the guard to a new allow-list model; likely outcome: a broad guard change that the guard tests must all re-pin, and an every-command regex pass on the unconfined hook path. 3. do less: fix (b) and (g) only and leave the rest queued; likely outcome: the audit flag and the recovery cap stay split. Choice 1 (75%): each member is a list entry, a gate condition, a constant or a test in the module that owns it; the cites (fmguard.py:7447 and 7449, dataproof.py:20) were read in this rewrite, and the regex's coverage of the state-folder names is not yet measured.
## Risks and rollback
Adding write names to the guard list (a, b) can refuse a legitimate write inside the state folder; each addition needs a test that proves the allowed path still passes. The guard fix (a, b) lands as its own commit so a regression reverts alone. The unconfined search runs only when the command names the state folder, so the hook path cost is measured before and after with plugin/tests/bench_hooks.py at close. A single recovery constant (e) must keep the manual and runner values equal to today. A per-directory cap (f) must not stop a skipped folder from being walked at all; a directory under the cap gives the same output as today.
## Execution prompt
## Steps
1. [ ] 1. T-7452/T-7453/T-7454 red-first: a from-import writer case for a briefed and a focused session, and an unconfined symlink/makedirs/chmod case, in plugin/tests/test_guard_writer_index.py and plugin/tests/test_guard_hardening.py; fix plugin/lib/fmguard.py: the unconfined early-exit at 7449 narrowed to commands that name the state folder, the level-2 gate at 7447 widened to briefed sessions for a computed state-folder write, the from-import resolved through the alias map (5831). Commit this fix alone, first.  <- CURRENT  <- CURRENT
2. [ ] 2. T-7691/T-7733 red-first: a WEAKENED? skip case in plugin/tests/test_audit.py and a Glob denial case in plugin/tests/test_lanepilot_fix.py; fix plugin/lib/sampo/cli.py (10123-10156) only if red. This step has no dependency on step 1's tests.
3. [ ] 3. T-7809 red-first: a single-constant case in plugin/tests/test_serve.py; move the two caps to lanes.py RECOVERIES_MAX (1661) and read it in serve.py.
4. [ ] 4. T-7276 red-first: a per-directory cap case and an identical-output case for a directory under the cap in plugin/tests/test_dataproof.py; replace SKIP_DIRS (plugin/lib/sampo/dataproof.py:20) with the cap, keeping the walk of every skipped folder.
5. [ ] 5. T-7747 red-first: a BusyLock case in plugin/tests/test_lanes.py pinning the comment's claim; fix the comment in plugin/lib/sampo/lanes.py. Run each new case by -k per step; the hook bench (plugin/tests/bench_hooks.py) before and after step 1 gives the numbers; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:42Z created
- 2026-12-01T03:44:03Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:49:51Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_writer_index.py', 'plugin/tests/test_guard_hardening.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/dataproof.py']
- 2026-12-01T03:49:57Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_writer_index.py', 'plugin/tests/test_guard_hardening.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/dataproof.py', 'plugin/tests/test_dataproof.py']
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- The guard gaps are one defect: T-7453 and T-7454 both say unconfined sessions skip `_CONFINED_WRITE_API` at `fmguard.py:7184-7186`, so `os.symlink`, `os.makedirs` and `os.chmod` into the state folder pass. T-7452 is the from-import variant: `from os import remove` aimed at a computed path is judged…
- The batch is independent small cleanups: T-7733 adds tests for a Glob denial with a pattern, a `permission_denials: true` envelope and a non-embedded state file; T-7747 corrects the "busy lock leaves the brief as it was" comment; T-7809 merges the manual and runner recovery caps into one constant; …
- T-7276 is a scanner change, not a guard change: replace the fixed skip list with a per-directory cap. It is linked to research T-7188, and the map does not name the symbol, so the reading rests on that link.
Approaches:
- Fix the guard in one change to `plugin/lib/fmguard.py`: remove the unconfined early-exit so the `_CONFINED_WRITE_API` check runs regardless of Landlock state, then resolve from-imports to their qualified name before matching. This covers T-7452, T-7453 and T-7454 together, with one regression case …
- Keep the guard fix in its own commit, then the comment (T-7747) and constant merge (T-7809) in a second, and T-7691 last, since it depends on the new tests existing.
- For T-7276, grep for the fixed skip set in the scanner behind T-7188 and replace it with a per-directory file-count cap. Directories under the cap should produce identical output to today.
Failure modes:
- Removing the unconfined branch can break legitimate unconfined writes into the state folder. The gates to watch are `python3 plugin/tests/run.py`, `python3 plugin/tests/e2e/roundtrip.py` and `fm doctor`.
- Matching by call text misses `import os as o`, `getattr(os, "remove")` and `os.path` aliasing. The check has to compare the resolved call target in `fmguard.py`, or the from-import fix only covers the literal form.
- A per-directory cap that stops silently drops files. T-7276 needs the scan to report truncation, or research review will treat unscanned directories as clean.
- T-7733 tests that only parse the envelope can pass without exercising the real `permission_denials: true` path in `plugin/lib/sampo/hooks.py`. Assert on the hook's output, not just the parser's.
## Dissent
- [x] rival reading: **The whole batch as one cleanup pass.** This adds smaller items in turn: — answered: rejected: 1 is the plan's Reading 1 (one batch, one gate run, one review; Interpretation). 4 (default-deny for every unresolved path on an unconfined session) is wider than T-7452 and T-7453, which n…
- [x] rival approach: **Remove the confinement gate.** In `fmguard.py` around 7184-7186, run the `_CONFINED_WRITE_API` membership check (`os.symlink`, `os.makedirs`, `os.chmod`, and the rest) whenever the resolved target sits under the state folder. Landlock then becomes an extra layer of defence rather than a precondit… — answered: adopted in part: the unconfined early-exit at fmguard.py:7449 is narrowed so _CONFINED_WRITE_API runs for an unconfined session when the command names the state folder; the rival's check on every unc…
- [x] rival approach: **Unify the attribute and import paths.** Resolve `from os import remove` aliases to the same qualified names that `os.remove` resolves to. Then send both through one state-folder judgement that runs before the scope check, so briefed and focused sessions also hit the level-2 refusal when the path … — answered: adopted: the from-import resolves through the existing alias map (fmguard.py:5831), and the level-2 gate at 7447 is widened so a briefed session's computed state-folder write is refused too; step 1 a…
- [x] rival approach: **Default-deny when the path can't be resolved.** If a writer from `_CONFINED_WRITE_API` gets a non-literal path and the session is unconfined, refuse or escalate instead of falling back to the scope check. — answered: rejected: 1 is the plan's Reading 1 (one batch, one gate run, one review; Interpretation). 4 (default-deny for every unresolved path on an unconfined session) is wider than T-7452 and T-7453, which n…
- [x] rival approach: **Pin it with tests.** Add cases to `plugin/tests/` covering unconfined sessions, briefed sessions, and sessions with no task focused, for each API. Also run `bench_hooks.py --runs 20`, because the extra check sits on the hook hot path. — answered: adopted in part: briefed, focused and unconfined cases for each API are added to the step 1 red tests; the bench_hooks.py before and after numbers are recorded at close (step 5). No bench is run in p…
- [x] rival approach: Fix the guard in one change to `plugin/lib/fmguard.py`: remove the unconfined early-exit so the `_CONFINED_WRITE_API` check runs regardless of Landlock state, then resolve from-imports to their qualified name before matching. This covers T-7452, T-7453 and T-7454 together, with one regression case … — answered: adopted: T-7454 is added to the step 1 criterion; the one guard change is the narrowed gate at fmguard.py:7449 plus the widened gate at 7447, with one regression case per API.
- [x] rival approach: Keep the guard fix in its own commit, then the comment (T-7747) and constant merge (T-7809) in a second, and T-7691 last, since it depends on the new tests existing. — answered: adopted in part: the guard fix is committed alone first (step 1) so it reverts alone. Rejected the T-7691 dependency: its tests are test_audit -k Weakened and test_lanepilot_fix -k GlobDenial and do …
- [x] rival approach: For T-7276, grep for the fixed skip set in the scanner behind T-7188 and replace it with a per-directory file-count cap. Directories under the cap should produce identical output to today. — answered: adopted in part: an identical-output criterion for a directory under the cap is in criterion 3 and step 4. Rejected the scanner premise: the T-7188 scanner (plugin/lib/sampo/serve.py:983 PLAN_SKIP_DI…
