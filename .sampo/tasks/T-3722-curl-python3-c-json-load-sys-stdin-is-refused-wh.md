---
id: T-3722
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-07T20:40:14Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# Curl … | python3 -c 'json.load(sys.stdin)' is refused when curl carries…
## Raw request
> FIX: curl … | python3 -c 'json.load(sys.stdin)' is refused when curl carries -d/--data*/--json/-u/--retry (_CURL_SAFE, fmguard.py ~2958, voids _writes_nothing for any other flag), though they write no local file, and the hint just says curl -s passes; accept those value flags, and have the hint name the flags that do write (-c cookie jar, -o, -D) (yeerr login flows, 3 stops today)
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
- 2026-11-07T20:40:14Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
