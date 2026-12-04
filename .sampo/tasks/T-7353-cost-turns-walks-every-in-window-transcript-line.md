---
id: T-7353
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T13:25:12Z
updated: 2026-12-03T07:23:48Z
asked: derived
---
# Cost --turns walks every in-window transcript line (no need filter): filter the walk to…
## Raw request
> cost --turns walks every in-window transcript line (no need filter): filter the walk to the lead's replies
## Interpretation
Reading 1 (chosen): `sampo cost --turns` reads the median lead turn via cost._lead_turn_tokens -> cost.lead_replies -> cost._entries, which os.walks every .jsonl of the project (subagent transcripts included, often 1000+ files) and json-parses every line holding "usage", only for lead_reply() to discard subagent entries afterwards; skip subagent files before opening them so the walk reads only the lead's transcripts. Reading 2 (ruled out): change the median/score maths or the ledger side of turn_waste; the request is about the transcript walk cost, not the numbers.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lead_replies never opens or parses a subagents/ transcript file and still returns the same lead replies — verify with `python3 plugin/tests/run.py test_cost -k TurnWasteWalk`
- [ ] existing lead-reply and per-lane cost tests stay green — verify with `python3 plugin/tests/run.py test_cost -k per_lane`
## Non-goals
## Approach (options → choice → why)
Option 1: add a `lead_only` flag to cost._entries that skips any path containing os.sep+'subagents'+os.sep before getmtime/open, and have lead_replies pass it; likely outcome: subagent files never opened, same replies, one small change. Option 2: use-what-exists: reuse the T-1116 mtime skip and need='"usage"' already there; fails if: they already apply, but subagent files are fresh and hold usage lines, so they still get parsed. Option 3: do-less: cache the median in the ledger; fails if: the cache goes stale and the walk is still done on a miss. Option 4: add a tighter line need such as '"type":"assistant"'; fails if: the transcript spacing differs and it drops real replies, and it leaves the subagent files opened. Choice 1 (85%): smallest, exact, keeps lead_reply as the backstop so results are identical.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_cost.py add class TurnWasteWalk(LaneCostBase) writing one lead transcript with a reply plus a s1/subagents/agent-1.jsonl with a usage line; patch builtins.open (or cost.json.loads) to record paths; assert lead_replies and _lead_turn_tokens return only the lead's reply and never touch the subagents file; run it red  <- CURRENT
2. [ ] In plugin/lib/sampo/cost.py add a keyword `skip_subagents=False` to _entries that drops paths containing os.sep+'subagents'+os.sep in the `paths` list comprehension (before getmtime/open); update its docstring
3. [ ] Pass skip_subagents=True from lead_replies (the only caller needing lead replies); keep lead_reply's own subagent check as the backstop; run the new test green, then test_cost -k per_lane and test_targets for lead_replies callers
4. [ ] Record before/after file opens or time on a project with subagent transcripts as evidence, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k TurnWasteWalk` → ✗ exit 1 · run.py: no test matches test_cost with -k TurnWasteWalk [ran] [world c30dcdb9a4] (2026-12-03T07:23:48Z)
## Log
- 2026-11-27T13:25:12Z created
## Follow-ups captured
