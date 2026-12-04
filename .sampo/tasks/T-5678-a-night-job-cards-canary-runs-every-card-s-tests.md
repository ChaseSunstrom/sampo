---
id: T-5678
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/night.py, plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# A night job `cards canary` runs every card's tests and quarantines a card after two…
## Raw request
> FEATURE: A night job `cards canary` runs every card's tests and quarantines a card after two failing nights, which rank and pick then skip @plugin/lib/sampo/night.py @plugin/lib/sampo/callcards.py
> CONTEXT: (C62, saving 1) night.py:104 jobs() lists about two dozen jobs and none touches callcards; a card closes only inside one Session after three failed calls (callcards.py:52, :1360) and a low pass rate only sorts it lower (:1263, :1723); the dead-man's switch for run and night exists (doctor.py:2336) and sentinel replays finished tasks' proofs nightly (night.py:30); cross-OS is premise-false for cards (landlock.py:64 is Linux only) although CI already runs macOS (test.yml:24-27). Tier hint: M.
> DONE-WHEN: the dry run lists the job :: sampo night --dry-run | grep -q "cards canary"
> DONE-WHEN: a card failing two canaries is quarantined and absent from rank :: python3 plugin/tests/run.py test_night -k cards_canary_quarantine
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
