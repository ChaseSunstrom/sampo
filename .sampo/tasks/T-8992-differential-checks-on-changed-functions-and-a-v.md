---
id: T-8992
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:18Z
updated: 2026-12-03T07:11:51Z
asked: verbatim
inferred_deps: [T-6197]
inferred_why: T-6197: named in its request
---
# Differential checks on changed functions, and a verifier that abstains when unsure
## Raw request
> FEATURE: Differential checks on changed functions, and a verifier that abstains when unsure
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: cli.py _ablate (about line 1714) and WEAKENED (10008), modmutate.py (mutation); verifier.py labelled (88), the LIVE gate (177), advice only (180-191). research/T-2977-verifier.md: pooled AUC 0.555 over 590 closes, close to chance, so today's verifier cannot carry selection. Missing: (1) each changed pure function runs old and new on generated inputs (property style, standard library only) and the report names inputs where behaviour changed; a change no criterion asks for becomes a review finding; (2) the verifier answers pass, fail or abstain, with an abstain band sized from the ledger so the verdicts it does give meet a stated precision (a conformal-style bound), and only those verdicts move anything; (3) agreement among k cheap samples becomes a verifier feature. Python first, behind an adapter so other languages can follow (T-6197).
> MUST: generated-input runs are time-bounded and run in the existing check sandbox; nothing new on a train's critical path.
> DONE-WHEN: a changed function's old-versus-new run names an input where they differ :: python3 plugin/tests/run.py test_verifier -k differential
> DONE-WHEN: the verifier abstains inside its band and its given verdicts meet the precision target on a fixture ledger :: python3 plugin/tests/run.py test_verifier -k abstain
## Interpretation
Reading 1 (chosen): two small off-critical-path pieces. (a) new plugin/lib/sampo/differential.py: given the old and new source of a Python module and a function name, run both on generated inputs (stdlib only, seeded, time-bounded, inside sandbox.run with fallback=True) and return the inputs where results differ, plus a review-finding line when the change is not named by any criterion; (b) verifier.py gets an abstain band: verdict(score, band) returns pass, fail or abstain, and band(scores, labels, precision) sizes it from a ledger with a conformal-style bound so the pass and fail verdicts it gives each meet the stated precision. Agreement among k cheap samples is added as one optional verifier feature (samples_agree) with default 0. Reading 2 (ruled out): wiring the abstain verdict into close_score as a live gate or running differential at `sampo task finish` on every close: that adds work to the close path, the verifier is near chance (AUC 0.555, T-2977) so it must stay shadow, and the task says only given verdicts move anything. Other languages (T-6197) only get an adapter seam, no code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a changed function's old-versus-new run names an input where they differ (and none when behaviour is equal, and a runaway input is cut at the time bound) — verify with `python3 plugin/tests/run.py test_verifier -k differential`
- [ ] the verifier abstains inside its band and its given verdicts meet the precision target on a fixture ledger — verify with `python3 plugin/tests/run.py test_verifier -k abstain`
- [ ] nothing new runs on a train's or close's critical path: differential is not imported by finish, check or land code, its run is sandboxed with a wall-clock bound, and close_score stays shadow-only — verify with `python3 plugin/tests/run.py test_verifier -k OffPath`
## Non-goals
## Approach (options → choice → why)
Option 1: one module differential.py with a PythonAdapter class (extract function via ast, generate inputs from the signature's annotations or defaults, run old and new in one sandboxed child with a wall-clock timeout) plus verifier.abstain functions; likely outcome: meets both criteria, about 250 lines, no hot path touched. Option 2: use-what-exists: reuse modmutate.py (mutation) and cli.py _ablate for the old-vs-new run; likely outcome: those mutate and ablate the repo's tests, not two versions of a function on generated inputs, so they need heavier reshaping than a fresh 80-line runner. Option 3: do-less: only the abstain band, skip differential; fails if: criterion 1 (an old-vs-new run naming a differing input) stays red. Option 4: hook differential and abstain straight into task finish; fails if: it adds time to every close and lets a chance-level verifier move outcomes, against the task's MUST. Choice 1 (80%): smallest change that meets both criteria, adapter seam for T-6197, nothing new at finish or on a train; wiring into review and close is left to a follow-up.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_verifier.py: class Differential (old and new source of a fixture function that differ only for negative input: the report names a negative input; identical sources report none; an infinite-loop new version is cut at the time bound and reported as a timeout; a changed function no criterion names yields a review-finding string) and class Abstain (planted ledger of scores and labels: band(scores, labels, precision=0.9) gives lo and hi, verdict() returns abstain inside it, and on the ledger the pass verdicts and the fail verdicts each reach 0.9 precision; with too little data the band is the whole range so it always abstains); plus class OffPath (source scan: no module on the finish, check or land path imports sampo.differential; differential.diff passes a timeout to sandbox.run; close_score's live flag is unchanged); confirm all three red.  <- CURRENT
2. [ ] Write plugin/lib/sampo/differential.py: PythonAdapter (ast-extract a top-level function by name, build seeded stdlib inputs from annotations, defaults and a few edge values, run old and new in one child via sandbox.run(fallback=True, timeout=bound, net off)), diff(old_src, new_src, name, seed, budget_s) returning {differs: [inputs with old and new result], timeouts, checked}, and finding(diffs, criteria_text) naming a change no criterion mentions; ADAPTERS dict keyed by file suffix so other languages can follow (T-6197).
3. [ ] In plugin/lib/sampo/verifier.py add band(scores, labels, precision) (sort scores, pick the narrowest lo and hi so the verdicts outside the band meet the precision at a conformal-style finite-sample bound, k+1 over n+1 correction), verdict(score, bnd) returning pass, fail or abstain, and agreement(samples) giving the share of k samples that agree, exposed as an optional feature that is 0 when absent; leave close_score shadow-only and unchanged; run both new test classes green and the whole test_verifier file green.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_verifier -k differential` → ✗ exit 1 · run.py: no test matches test_verifier with -k differential [ran] [world c30dcdb9a4] (2026-12-03T07:11:51Z)
- (ac 2) `python3 plugin/tests/run.py test_verifier -k abstain` → ✗ exit 1 · run.py: no test matches test_verifier with -k abstain [ran] [world c30dcdb9a4] (2026-12-03T07:11:51Z)
- (ac 3) `python3 plugin/tests/run.py test_verifier -k OffPath` → ✗ exit 1 · run.py: no test matches test_verifier with -k OffPath [ran] [world c30dcdb9a4] (2026-12-03T07:11:51Z)
## Log
- 2026-11-30T18:41:18Z created
## Follow-ups captured
