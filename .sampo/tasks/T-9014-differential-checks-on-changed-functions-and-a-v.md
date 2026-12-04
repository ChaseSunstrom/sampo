---
id: T-9014
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:33Z
asked: verbatim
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
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:16:27Z created
- 2026-11-30T19:21:33Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
