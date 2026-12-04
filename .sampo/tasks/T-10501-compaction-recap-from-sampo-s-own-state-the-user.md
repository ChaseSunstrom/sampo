---
id: T-10501
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-10498]
source: discovered
created: 2026-12-03T19:02:44Z
updated: 2026-12-03T19:03:36Z
asked: derived
---
# Compaction recap from Sampo's own state: the user's last asks verbatim, open promises, standing steers (T-4131 part 2)
## Raw request
> Compaction recap from Sampo's own state: the user's last asks verbatim, open promises, standing steers (T-4131 part 2)
## Interpretation
Reading 1 (chosen): on a compact SessionStart, Sampo adds a recap built from its own files (the user's last asks word for word from the steers book and session prompts, the open promises from the ledger T-10498, the standing steers from c.steer_rules), inside CTX_BUDGET next to _requests_note. Reading 2 (ruled out): shrink context or compact less: the ask is what survives a compaction, not how often it happens.
## Assumptions (confidence)
## Acceptance criteria
- [ ] After a compaction the SessionStart additionalContext carries, from Sampo's own state, the user's last asks word for word, the open promises and the standing steers, and the whole context stays within CTX_BUDGET — verify with `python3 plugin/tests/run.py test_compact_recap`
## Non-goals
## Approach (options → choice → why)
Option 1: a recap builder beside _requests_note on the compact branch, capped by the same room calculation; likely outcome: asks and steers survive every compaction at a few hundred bytes. Option 2: use-what-exists: lengthen _requests_note; likely outcome: it only knows task briefs, not asks or steers. Option 3: do-less: point at sampo task show; fails if the agent still loses the user's words, which is the reported miss. Option 4: read the transcript for the asks; fails if the format changes and a parse lands on a hook. Choice 1 (70%): own state, capped, deterministic.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first (red today): a compact start carries the asks, promises and steers and stays inside the cap  <- CURRENT
2. [ ] Build the recap from the steers book, session prompts, the promise ledger (T-10498) and c.steer_rules; add it beside _requests_note on a compact start
3. [ ] Run test_compact and test_compact_recap, then sampo check
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:44Z created
- 2026-12-03T19:02:58Z set depends_on=['T-10498']
## Follow-ups captured
