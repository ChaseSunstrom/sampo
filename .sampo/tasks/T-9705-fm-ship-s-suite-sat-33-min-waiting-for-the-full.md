---
id: T-9705
type: FEATURE
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:13Z
updated: 2026-12-03T18:45:08Z
asked: derived
---
# fm ship's suite sat 33 min 'waiting for the full suite running in fm-verify-*' (run.py…
## Raw request
> fm ship's suite sat 33 min 'waiting for the full suite running in fm-verify-*' (run.py waits on another full suite), then timed out at 7200 s and its refusal named no class (exit -15, 'no failing class named'). Ship should share or skip a concurrent verify's results for the same tree, and a timeout should name the classes that never finished and the ones already red (release.py:1604, train.py:4004)
> (a follow-up captured on T-5955)
## Interpretation
Reading 1 (chosen): a ship's full suite (tests/run.py origin ship, rank ship) waits on the machine's one full-suite slot (suite_slot) behind the post-merge verify's full suite of the same code tree (cwd fm-verify-*), and then either asks it to end (T-6032, so the verify's finished classes are lost) or waits for it, and in both cases reruns every class from scratch; when the holder runs the same code tree the ship should wait for it without ending it and then reuse the classes it recorded green at that tree (the run records and the reuse check, known_red, that tests/run.py already has), so the ship runs only what is left. Reading 2 (ruled out): fix the 7200 s cap and the 'no failing class named (exit -15)' refusal; that is T-9174's plan (SlotCredit, TimedOut criteria) and T-8543's, so this task takes only the share-or-skip half and leaves the timeout wording to T-9174. Reading 3 (ruled out): let a ship skip every class a verify ran regardless of tree; a different tree proves nothing about the code being pushed, and T-6006 keeps the ship's run full on purpose, so reuse needs an exact code-tree match plus the existing red-record and resample checks.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a ship-rank run whose tree id equals the lock holder's (a low-rank verify) does not write the end-request marker, waits, and after the holder ends runs only the classes not recorded green at that tree, its output naming the reused classes; a holder of a different tree is still asked to end and nothing is reused — verify with `python3 plugin/tests/run.py test_run -k SameTree`
- [ ] a ship that reuses classes still runs any class recorded red or unrecorded at that tree and any class the resample draws, and the run's record marks which classes were reused and from which origin, so a red is never hidden by reuse — verify with `python3 plugin/tests/run.py test_run -k SameTreeReuseChecks`
- [ ] the existing suite-slot, preempt and ship tests stay green — verify with `python3 plugin/tests/run.py test_run test_land_ship test_ship_waits_for_ship`
## Non-goals
## Approach (options → choice → why)
Option 1: the suite lock file (pid, cwd, at, rank) also records the holder's code tree id (the tree() value run.py already computes before it takes the slot); a ship-rank waiter whose own tree id equals the holder's does not ask it to end (_ask_to_end skips it), keeps waiting inside the ship's slot budget, and once the slot frees runs with reuse on for origin ship only in that case (SAME_TREE flag), so classes green at that tree in the run records are skipped, with the same known_red check and the same resample rate the land gate uses, and the run says 'reused N classes the verify of the same tree ran' in its output. likely outcome: the ship behind a same-tree verify finishes in the time the remaining classes need, no suite runs twice, and a different-tree holder behaves exactly as today (asked to end if low). Option 2: use-what-exists: add origin ship to REUSING in tests/run.py so any ship reuses green records at the same code. likely outcome: simple, but it silently weakens the ship's full run against every stale or cross-run record, which T-6006 refused on purpose; too broad. Option 3: do-less: only print who the ship waits for and the verify's tree. fails if: the ship still waits 33 min and still reruns every class, so the request is not met. Option 4: a ship waiting on a same-tree verify skips the suite entirely when the verify ends green. fails if: the verify may be a partial or resampled run and the ship push gate needs its own full evidence; a skip with no per-class record check is unsafe. Choice 1 (65%): the narrowest change that shares real work: reuse only on an exact code-tree match, through the checks the land gate already trusts, with every other path unchanged.
## Risks and rollback
Risk: reuse hides a red or a stale record; mitigated by exact code-tree match, the known_red check and the resample, and reuse only for a ship that waited on a same-tree holder. Risk: an older lock file has no tree field, treated as a different tree (today behaviour). Rollback: revert the one commit; a missing tree field restores the old ask-to-end path.
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_run.py (a SameTree class beside SuiteSlot: a fake low holder with a lock file naming tree X and a ship-rank waiter with tree X, versus tree Y), covering the no-end-request, the reuse of recorded-green classes, and the unchanged different-tree path; read suite_slot, _ask_to_end, _lock_holder, tree(), known_red and the reuse block (~3730-3790) in plugin/tests/run.py first, and note that T-9174 also edits release.py/train.py ship caps: stay out of those files  <- CURRENT
2. [ ] plugin/tests/run.py: write the code tree id into the lock file (the holder's tree, already computed before suite_slot is entered at ~3822: pass it in), have _ask_to_end skip a holder whose tree equals the waiter's, and let a ship run that waited on a same-tree holder set reuse (the REUSING path) for that run only, keeping known_red and sample_rate and printing a line naming the reused classes and the verify they came from
3. [ ] Run the three criteria, then sampo check --affected; document the rule in the suite-slot docstring and the tests README line on ship runs; close T-9705 noting its timeout sentence is owned by T-9174
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T22:17:13Z created
## Follow-ups captured
