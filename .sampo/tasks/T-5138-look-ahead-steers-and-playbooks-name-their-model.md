---
id: T-5138
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/ahead.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/playbooks.py, plugin/tests/test_purpose_text_jobs.py]
depends_on: [T-5135]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-28T22:17:17Z
parent: T-4316
big_key: h3b
big_sig: e15ab8e1
harness_plan: big
batched_in: T-6666
---
# Look-ahead, steers and playbooks name their model jobs
## Raw request
> Child h3b of T-4316 (Hands): Look-ahead, steers and playbooks name their model jobs
## Interpretation
T-4316's Design, the interfaces this child touches:
- none names its files: read T-4316's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a complete stub that records each call, every model call in ahead, steermeter and playbooks sends the purpose its job is (text, structured or reasoning) and picks through moonscale's picker or route for it, never a profile whose avoid names it — verify with `python3 plugin/tests/run.py test_purpose_text_jobs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with stub profiles and a recording complete  <- CURRENT
2. [ ] purpose at each call site
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-26T01:50:14Z batched into T-6666
## Follow-ups captured
- [ ] FIX: FIX: T-6158 review LOWs left out of T-6358: _lane_head returns "" under the reftable backend so the start memo's key drops the HEAD; two PreToolUse processes read-modify-write lane-start-memo.json with no lock (one attempt is dropped, a se… (f-5bcdbe3a discovered) — whole text: audits/T-5138.finding-5bcdbe3a.md
- [ ] FEATURE: Lessons readers skip 'none:' lessons (recall.py, playbooks.py, map.py, split.py, ideas.py): drafted placeholders from T-7329 must not reach recall or playbooks (f-3be4c183 discovered)
- [ ] FEATURE: open_asks archive reads disagree: the scorecard counts archived done asks as landed, but ahead.py:740 (asks_waiting) and concerns.py fold/hold still read archive-exclusive briefs, so the same ask can be landed on one reader and open on ano… (f-1f631bf5 discovered) — whole text: audits/T-5138.finding-1f631bf5.md
