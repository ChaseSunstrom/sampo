---
id: T-6475
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:47:58Z
updated: 2026-12-02T19:16:43Z
asked: derived
done_in: T-8313
---
# Runners start themselves: a sampo-run user service (or the drive/Stop hook) keeps one…
## Raw request
> FEATURE: runners start themselves: a sampo-run user service (or the drive/Stop hook) keeps one sampo run going whenever the queue has runnable work and usage pace allows, restarts it after a crash, reboot or reset, and stops on sampo pause; today a run only exists if the lead starts it by hand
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
- 2026-11-25T17:47:58Z created
- 2026-11-25T18:33:43Z steer: also a drain (stop starting, finish live lanes, exit) so a code upgrade restarts the runner without killing six sessions; 2026-11-25 the old-code runner had to be SIGTERMed with its workers, losing ~6 min each
- 2026-11-29T23:25:46Z batched into T-8313
- 2026-12-02T19:16:43Z done in T-8313 (batch)
## Follow-ups captured
