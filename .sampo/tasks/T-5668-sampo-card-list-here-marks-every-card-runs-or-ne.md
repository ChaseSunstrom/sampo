---
id: T-5668
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# `sampo card list --here` marks every card runs or needs (confinement, Chromium, a local…
## Raw request
> FEATURE: `sampo card list --here` marks every card runs or needs (confinement, Chromium, a local model) with the reason, from one probe @plugin/lib/sampo/callcards.py
> CONTEXT: (C54, saving 3) doctor has 86 check rows incl. check_landlock (doctor.py:3384, asks only landlock.available(), not the seccomp filter callcards.confinement needs, callcards.py:613), check_sandbox (:3394) and check_headless (:3401); nothing says which cards run here: art-* checkers exit environment with no browser (artkit.py header), model cards need a local server, and `sampo card list` prints all 73 with no status. Tier hint: S.
> DONE-WHEN: a card whose checker needs a browser shows `needs: chromium` when none is found :: python3 plugin/tests/run.py test_callcards -k list_here_marks_needs
> DONE-WHEN: with confinement unavailable every card shows `needs: confinement` and the verb exits 0 :: python3 plugin/tests/run.py test_callcards -k list_here_without_confinement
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
