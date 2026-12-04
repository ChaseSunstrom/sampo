---
id: T-10468
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:23Z
updated: 2026-12-03T16:59:46Z
asked: derived
---
# Shadow agreement table: per-lens local-versus-Claude agreement, 'too few' under 20 rows
## Raw request
> Shadow agreement table: per-lens local-versus-Claude agreement, 'too few' under 20 rows
## Interpretation
Reading 1 (chosen): the local_parity rows already hold local and Claude verdicts per lens and class, and sampo cost --local-parity prints agreement per lens and class; what is missing is a per-lens roll-up across classes with a 'too few' floor of 20 rows, a note that agreement is not correctness, and the verdict cache key on each row. Reading 2 (ruled out): a new storage of verdicts beside Haiku's, because the ledger rows already carry both verdicts.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Fixture local_parity rows give per-lens agreement counts across classes in sampo cost --local-parity, a lens under 20 rows reads 'too few', a note says agreement is not correctness, each row carries the verdict cache key — verify with `python3 plugin/tests/run.py test_lanepilot -k ShadowAgreement`
## Non-goals
## Approach (options → choice → why)
Option 1: pure function lens_agreement(rows) in lanepilot plus a text and json section in cost._local_parity; likely outcome: small, tested on fixture rows. Option 2: use-what-exists: only reuse the per-class lines already printed; likely outcome: no per-lens total and no too-few floor, so the done-when is unmet. Option 3: do-less: print the note only; fails if: lenses under 20 rows are not marked. Option 4: rework models.promote_verdict to read the table; fails if: it touches the gate that governs promotion, which must stay frozen-rows based. Choice 1 (85%): smallest change that gives the per-lens table and keeps the promotion gate untouched.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: ShadowAgreement tests in plugin/tests/test_lanepilot.py seeding local_parity rows for two lenses (25 rows and 5) and checking counts, 'too few' and the note  <- CURRENT
2. [ ] Add lanepilot.lens_agreement(rows) (per lens: n, agreed, pct, too_few under 20) and log the verdict cache key in the local_parity row
3. [ ] Print the per-lens table and the note in cost._local_parity text and json; run the test_lanepilot class and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ShadowAgreement` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k ShadowAgreement [ran] [world c30dcdb9a4] (2026-12-03T16:59:46Z)
## Log
- 2026-12-03T16:59:23Z created
## Follow-ups captured
