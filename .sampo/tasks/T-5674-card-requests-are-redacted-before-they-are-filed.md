---
id: T-5674
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-27T07:40:47Z
done_in: T-6626
---
# Card requests are redacted before they are filed: pick() writes the task text unredacted…
## Raw request
> FIX: Card requests are redacted before they are filed: pick() writes the task text unredacted to requests.jsonl @plugin/lib/sampo/callcards.py
> CONTEXT: (C57, saving 1) callcards.py:1746 appends {"text": str(text)[:2000]} through core.append_line (core.py:3312, no redaction) on every pick miss; 35 of the 92 rows in state/callcards/requests.jsonl carry raw task text, so a token pasted into a task lands in state; calls.jsonl keeps no inputs (callcards.py:1211). The jail itself is built (callcards.py:613, :68, test_callcards.py:44-400); missing: a live self-test (doctor.py:3384 asks only landlock.available()). Tier hint: S.
> DONE-WHEN: a task containing a token-shaped string is filed redacted :: python3 plugin/tests/run.py test_callcards -k pick_miss_redacted
> DONE-WHEN: doctor runs a jail self-test row: a jailed child fails to read ~/.ssh, open a socket and write outside scratch :: python3 plugin/tests/run.py test_doctor -k card_jail_self_test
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
- 2026-11-26T01:49:45Z batched into T-6626
- 2026-11-27T07:40:47Z done in T-6626 (batch)
## Follow-ups captured
