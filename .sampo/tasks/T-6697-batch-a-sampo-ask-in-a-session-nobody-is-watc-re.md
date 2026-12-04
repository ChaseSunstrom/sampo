---
id: T-6697
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/risk.py, plugin/lib/sampo/session.py, plugin/lib/sampo/budget.py, plugin/tests/test_risk.py, plugin/tests/test_risk_collisions.py]
depends_on: []
source: user
created: 2026-11-26T01:50:31Z
updated: 2026-12-02T16:30:20Z
asked: derived
batch: [T-3909, T-3910, T-4162]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_risk.py, python3 -m pytest -q plugin/tests/test_risk_collisions.py]
rival_at: 2026-12-02T11:15:23Z
rival_split: true
---
# Batch: A sampo ask in a session nobody is watc…; Refused closes spend the risk budget: t…; The risk budget counts the g…
## Raw request
> T-3909: A sampo ask in a session nobody is watching blocks it for hours: the JARVIS session sat at a credentials-grant prompt from ~10:30 to 12:35 UTC on 2026-11-08 (its risk budget had stepped autonomy down to standard), doing nothing; under full autonomy or a 'never ask' profile, record the ask for the owner's next look (sampo ask --defer), refuse the one command without a prompt, and let the session move to other work; and the profile never reached the box (machine-local), so its 'never ask' line was missing there: the sync carries the seed
> T-3910: Refused closes spend the risk budget: the JARVIS box hit 106 of 6 points on 2026-11-08 (43 failed closes x2, many from Sampo's own false refusal of a valid compose override, T-3897), so autonomy stepped down to standard and the unattended session started asking the owner (L-plan approvals, a guard grant) and sat waiting; a close Sampo refused is its gate working, not the session taking a risk: count only refusals the session then worked around, or cap failed closes' share, and never let a step-down turn into a blocking prompt when nobody is watching (T-3909)
> T-4162: FIX: the risk budget counts the guard's own can't-parse refusals as risk ('106 of 6' on the JARVIS box) and steps autonomy down; 98 of 146 blocks there were parse gaps, not dangers (T-4157): count only blocks of a real category
## Interpretation
Reading 1: do T-3909, T-3910, T-4162 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6697. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3909: A sampo ask in a session nobody is watching blocks it for hours: the JARVIS session sat… works — verify with `pytest -q -k "ask and defer and unwatched"`
- [ ] T-3910: Refused closes spend the risk budget: the JARVIS box hit 106 of 6 points on 2026-11-08… works — verify with `pytest -q -k "refused_close and risk_budget"`
- [ ] T-4162: The risk budget counts the guard's own can't-parse refusals as risk ('106 of 6' on the… works — verify with `pytest -q -k "parse_refusal and risk_budget"`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add the unattended defer and refuse path to the existing sampo ask and guard code, and count refusals inside the current risk-budget counter; fails if: the budget counter has no seam to tell refused closes from worked-around ones, which forces a rewrite. 2. do less: fix only the T-4162 exclusion of parse refusals and leave T-3909 and T-3910 for a later batch; likely outcome: refused closes still spend the budget and unattended sessions still block on prompts. 3. separate unattended-mode layer that decides defer or refuse per profile; fails if: it duplicates the profile check already in the guard and the two drift apart. Choice 1 (65%): it changes the fewest call sites and the three members share one counter, so one seam covers all three; the rewrite risk is real but the existing tests should expose it early.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3909: A sampo ask in a session nobody is watching blocks it for hours: the JARVIS session sat…  <- CURRENT
2. [ ] T-3910: Refused closes spend the risk budget: the JARVIS box hit 106 of 6 points on 2026-11-08…
3. [ ] T-4162: The risk budget counts the guard's own can't-parse refusals as risk ('106 of 6' on the…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:31Z created
- 2026-11-27T21:02:27Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T21:02:34Z planning pass: scope plugin/lib/sampo/risk.py, plugin/lib/sampo/session.py, plugin/lib/sampo/budget.py, plugin/tests/test_risk.py, plugin/tests/test_risk_collisions.py
- 2026-12-02T16:30:20Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- The risk budget (likely in `plugin/lib/fmguard.py` or `plugin/lib/sampo/core.py`) should count only blocks of a real danger category. The guard's own can't-parse refusals, parse gaps, and refused closes (T-3910, T-4162) must not spend points, so "106 of 6" stops stepping autonomy down. This is the …
- A step-down to standard autonomy must never produce a blocking prompt when no one is watching (T-3909, T-3910). This is a separate behaviour in the ask path in `plugin/lib/sampo/cli.py` and `hooks.py`. Under full autonomy or a 'never ask' profile, `sampo ask --defer` records the ask for the owner, …
- The machine-local profile never reached the box, so its 'never ask' line was missing (T-3909). The sync should carry the seed. This is the least specified reading, and it may be the same as a defaults/seed fix rather than a sync fix.
- A narrower reading: only fix the false refusal of a valid compose override (T-3897), which produced most failed closes. That is the upstream cause, but the tickets ask for budget accounting, not parser repair.
Approaches:
- Tag each guard block with a category, with a distinct "parse-gap/can't-parse" or "gate-refusal" value in the guard's return (`fmguard.py`). Make the budget accumulator skip untagged or non-danger categories. This is the smallest change and matches T-4162 literally. It turns on whether blocks alread…
- Keep counting refusals but cap failed closes' share of the budget (T-3910's alternative). It is simpler where categories are unreliable, but it still charges for false refusals.
- Make the ask path unattended-aware: detect no attached TTY or owner, then default to defer-and-refuse-one-command whenever the budget steps autonomy down, not only under full autonomy or 'never ask' (`cli.py` ask handler and `hooks.py`). Pair this with count-only-real-danger so the step-down is rar…
- For the seed, ship a default 'never ask' line in the synced seed, not the machine-local profile, and have the box load it when the profile is absent. Verify it with `fm doctor`.
Failure modes:
- Parse-gap detection is by string match on the refusal message. A reworded message silently goes back to being counted, or a real danger is misclassified as a parse gap and stops being counted. That hides actual risk. T-4157's 98 of 146 split needs a fixture.
- Existing budget history or ledger rows lack a category. Replay (`fm replay`) or reads of old data then recompute "106 of 6" differently, or crash on a missing field.
- The deferred ask is recorded but never surfaced. The owner's "next look" has no consumer, so the work is lost, or the refused command is retried in a loop and the session still stalls.
- Do not treat "refused then worked around" as the criterion without a definition. Detecting a workaround needs session-level state that `hooks.py` may not keep, so the count could be silently zero and real risk is never charged.
## Dissent
- [x] rival reading: The risk budget (likely in `plugin/lib/fmguard.py` or `plugin/lib/sampo/core.py`) should count only blocks of a real danger category. The guard's own can't-parse refusals, parse gaps, and refused closes (T-3910, T-4162) must not spend points, so "106 of 6" stops stepping autonomy down. This is the … — answered: adopted: the risk budget must count only blocks of a real danger category. T-3910 and T-4162 both need this, and it is the shared seam for the batch.
- [x] rival reading: A step-down to standard autonomy must never produce a blocking prompt when no one is watching (T-3909, T-3910). This is a separate behaviour in the ask path in `plugin/lib/sampo/cli.py` and `hooks.py`. Under full autonomy or a 'never ask' profile, `sampo ask --defer` records the ask for the owner, … — answered: adopted: a step-down to standard autonomy must never produce a blocking prompt when no one is watching. T-3909 requires that an unwatched ask is deferred and the one command refused.
- [x] rival reading: The machine-local profile never reached the box, so its 'never ask' line was missing (T-3909). The sync should carry the seed. This is the least specified reading, and it may be the same as a defaults/seed fix rather than a sync fix. — answered: adopted: the brief names the machine-local profile as missing on the box, so the seed carries a default 'never ask' line and fm doctor verifies it. This is a small default, not a sync redesign.
- [x] rival reading: A narrower reading: only fix the false refusal of a valid compose override (T-3897), which produced most failed closes. That is the upstream cause, but the tickets ask for budget accounting, not parser repair. — answered: rejected: the compose-override false refusal (T-3897) is upstream of the budget. The tickets ask for budget accounting and unattended handling, so that repair is tracked separately, not in this batch.
- [x] rival approach: Tag each guard block with a category, with a distinct "parse-gap/can't-parse" or "gate-refusal" value in the guard's return (`fmguard.py`). Make the budget accumulator skip untagged or non-danger categories. This is the smallest change and matches T-4162 literally. It turns on whether blocks alread… — answered: adopted: tag each guard block with a category, with a distinct parse-gap and gate-refusal value, and have the accumulator skip untagged or non-danger categories. This is the smallest change that matc…
- [x] rival approach: Keep counting refusals but cap failed closes' share of the budget (T-3910's alternative). It is simpler where categories are unreliable, but it still charges for false refusals. — answered: rejected: capping failed closes' share still charges for false refusals. T-3910 says refusals must not spend the budget, so a cap is at most a fallback.
- [x] rival approach: Make the ask path unattended-aware: detect no attached TTY or owner, then default to defer-and-refuse-one-command whenever the budget steps autonomy down, not only under full autonomy or 'never ask' (`cli.py` ask handler and `hooks.py`). Pair this with count-only-real-danger so the step-down is rar… — answered: adopted: detect no attached TTY or owner, and default to defer-and-refuse-one-command whenever the budget steps down. This is paired with counting only real danger, so step-downs are rare.
- [x] rival approach: For the seed, ship a default 'never ask' line in the synced seed, not the machine-local profile, and have the box load it when the profile is absent. Verify it with `fm doctor`. — answered: adopted: same as the seed fix above. The 'never ask' default is shipped in the synced seed and loaded when the machine-local profile is absent.
