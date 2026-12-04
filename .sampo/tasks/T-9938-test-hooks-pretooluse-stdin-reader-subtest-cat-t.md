---
id: T-9938
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T06:51:07Z
updated: 2026-12-03T17:49:01Z
asked: derived
done_in: T-10048
---
# test_hooks PreToolUse stdin-reader subtest (cat > /tmp/x; python3 - <<EOF) fails on base…
## Raw request
> test_hooks PreToolUse stdin-reader subtest (cat > /tmp/x; python3 - <<EOF) fails on base 8fb641ab90 as well: it is not caused by T-6845
> (a follow-up captured on T-6845)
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
- 2026-12-02T06:51:07Z created
- 2026-12-03T17:49:01Z done in T-10048: done on trunk: T-10048 (e3f594f729) moved the draft off the real /tmp/x; test_hooks test_a_bare_stdin_reader_is_refused_before_it_hangs green
## Follow-ups captured
