---
id: T-5658
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/cards/_lib/cardkit.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-27T07:40:47Z
done_in: T-6626
---
# `sampo card call` read output is a compact text form: py-outline of macros.py prints 800…
## Raw request
> FIX: `sampo card call` read output is a compact text form: py-outline of macros.py prints 800 bytes or less (3,869 now) @plugin/lib/sampo/callcards.py @plugin/cards/_lib/cardkit.py
> CONTEXT: (extra block from C48 and C54 grounding, saving 4) `sampo card call py-outline path=plugin/lib/sampo/macros.py` printed 3,869 bytes in 137 lines for an 8,488-byte file, where `sampo outline` prints 367 bytes in 12 lines and compact JSON of the same facts is still 2,918 bytes; callcards.py:1937 pretty-prints facts with json.dumps(indent=2), so a card in the lead session costs ten times its native verb. Tier hint: S.
> DONE-WHEN: the default output of a read card is one line per item (a card may declare how) and --json keeps the full facts :: test "$(sampo card call py-outline path=plugin/lib/sampo/macros.py | wc -c)" -le 800
> DONE-WHEN: a test pins the text form and its --json equivalence :: python3 plugin/tests/run.py test_callcards -k cli_facts_compact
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
- 2026-11-26T01:49:45Z batched into T-6626
- 2026-11-27T07:40:47Z done in T-6626 (batch)
## Follow-ups captured
- [captured T-7228] FIX: sampo card suggest: a card's inputs pattern runs fullmatch over every tracked file name, so a catastrophic-backtracking pattern hangs suggest and the session hand (callcards.py:650); reject nested quantifiers at load or bound per-name matc… (f-3ce16d19 discovered) — whole text: audits/T-5658.finding-3ce16d19.md
- [captured T-7229] FIX: sampo card suggest --json: json.dumps escapes non-ASCII, so ten 60-character non-ASCII purposes break the 2 KB bound (callcards.py:2312); emit ensure_ascii=False with a byte cap and a test (f-b14742a1 discovered)
- [captured T-7230] FIX: sampo card suggest counts untracked, non-ignored files, but the request says tracked files (callcards.py:581 via repo_files); decide and test the tracked-only rule for suggest (f-08ca1f15 discovered)
