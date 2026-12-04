---
id: T-5301
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:42Z
updated: 2026-12-01T20:38:20Z
review_freed: 2026-11-22T19:00:38Z
done_in: T-6795
---
# The bus note rewrites the session's seen mark with an fsync on every tool call, even with no new mail: the slowest PreToolUse stage under disk load (up to 4.4 s)
## Raw request
> The bus note rewrites the session's seen mark with an fsync on every tool call, even with no new mail: the slowest PreToolUse stage under disk load (up to 4.4 s)
## Interpretation
Reading 1 (taken): hooks.log on 2026-11-19 has 635 PreToolUse lines naming note.bus, at 0.9-4.4 s while start, imports and state took under 50 ms; bus.unread reads a 32 KB mail file and then always calls c.write_atomic on seen-SID, which fsyncs; under the trains' and cargo builds' disk load an fsync per tool call per session is the cost. Reading 2 (ruled out): the mail read itself; 71 lines parse in well under a millisecond.
## Assumptions (confidence)
## Acceptance criteria
- [ ] bus.unread writes seen-SID only when the newest message is newer than the stored mark (or none is stored), so a call with no new mail does no write; mail is still shown once and a full disk still shows it again next call — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
## Approach (options → choice → why)
1) Write only on change: compare max(t) with the stored mark; likely outcome: note.bus drops to the read, under 5 ms; fails if: the first-call path (no mark yet) must still write, which it does.
2) Use what exists: the hook already checks mail.jsonl exists; add an mtime check of mail.jsonl against seen-SID and skip the read too; likely outcome: even less work; fails if: clock skew or a rewritten mail file with an older mtime hides mail.
3) Do less: write without fsync (plain write + rename); likely outcome: most of the gain; fails if: a crash loses the mark and mail shows twice, which is harmless but noisy.
Choice: 1 (90%), the smallest change that removes the write.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test: two unread() calls with no new mail write the seen file once (mtime and a write_atomic spy); new mail after them is shown once and marked  <- CURRENT
2. [ ] compare the newest t with the stored mark before write_atomic; measure note.bus in hooks.log over an hour before and after
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:42Z created
- 2026-11-19T06:13:58Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_bus`
- 2026-11-19T06:40:42Z blocked: waits on landing: lane brief refused (23 finished lanes unmerged, cap 20) and the trunk's working tree is under T-5339's full gate run; it moves once train 7 lands (then a builder, or on trunk between trains)
- 2026-11-22T19:00:43Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T01:51:21Z batched into T-6795
- 2026-12-01T20:38:20Z done in T-6795 (batch)
## Follow-ups captured
