---
id: T-6122
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:28:22Z
updated: 2026-11-23T03:39:59Z
asked: verbatim
batched_in: T-6149
---
# Compact-output (plugin/hooks/compact) gets content-aware shrinkers, all stdlib and…
## Raw request
> FEATURE: compact-output (plugin/hooks/compact) gets content-aware shrinkers, all stdlib and deterministic. (1) A JSON array of objects keeps its key schema once, the first and last items, every item with an error, failure or outlier value, and a count of the rest. (2) Log lines are grouped by template, with numbers, hashes and times masked, as one line plus a count, and failure lines are kept byte for byte. (3) The existing head/failures/tail cut stays the fallback. It runs in shadow first: sampo compact-output shows the characters each shrinker would cut, and how often the model then reads the saved full text, which counts as a miss. It turns on per shrinker only when its miss rate is under 5% over 200 outputs. Also check whether Claude Code lets a PostToolUse hook replace Read, Grep and MCP output; if it does, cover those too, otherwise file it as a follow-up.
> CONTEXT: the user (2026-11-22) asked whether Headroom (an Apache-2.0 context compression layer for agents, github.com/headroomlabs-ai/headroom) would be useful in Sampo or is already covered. Headroom compresses tool outputs before they reach the model: JSON arrays (SmartCrusher, 60-95% claimed), logs, code by AST and prose by a small local model, with the originals kept for a retrieve tool. It runs as a library, a proxy or an MCP server, and claims about 20% fewer tokens on coding agents. Sampo already covers part of it: compact-output (T-0783) cuts Bash outputs over 6,000 chars to head, failure lines and tail, and saves the full text; T-6064 stops re-reads of unchanged files; terse rules; the lesson and friction loop (T-6109); cache-bust costing (T-1820). Not adopted as a proxy: it would sit in the API auth path, its prose model would run on this machine (no local models here), and rewriting history can bust the prompt cache. The parts worth taking are its deterministic shrinkers and putting compression in Sampo's own headless client.
> DONE-WHEN: a 400-item JSON array and a 5,000-line repetitive log are cut by at least 80% with every failure line and error item kept, and shadow mode records cuts and full-text reads per shrinker :: python3 plugin/tests/run.py test_compact -k Shrinkers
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
- 2026-11-23T03:28:22Z created
- 2026-11-23T03:39:59Z batched into T-6149
## Follow-ups captured
