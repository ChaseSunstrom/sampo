---
id: T-5885
type: FEATURE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:19:44Z
updated: 2026-11-26T00:07:59Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T16:20:33Z
plan0_scope: []
builder_returned: 2026-11-22T16:24:32Z
pilot_for: 2026-11-22T16:24:32Z
lane_stop: merged 2026-11-22T19:08:27Z
review_tree: d450893e9c77
reviewed_tip: 53202d206f0e0cf7836b4a63c70c84b551d64d46
ptier: risky
ptier_why: sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/lib/fmguard.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/protocols.json, plugin/tests/killguard.py, 3 left out
verified: strong
---
# Claude Code sessions and builders get the call cards as tools: the plugin manifest ships sampo mcp (card_find, card_call, do) so cards appear as deferred tools; today the server exists but registering it was left as a manual step nobody took
## Raw request
> Claude Code sessions and builders get the call cards as tools: the plugin manifest ships sampo mcp (card_find, card_call, do) so cards appear as deferred tools; today the server exists but registering it was left as a manual step nobody took
## Interpretation
plugin/lib/sampo/mcp.py serves card_find/card_call (T-5603) and do (T-3923), read-only, redacted, nothing for a sensitive project; its docstring says registering is the user's step. Claude sessions use native Read/Grep and never see cards. Deferred MCP tools cost only their names in context. Decision recorded as outward: ship it in plugin/.claude-plugin/plugin.json.
## Assumptions (confidence)
## Acceptance criteria
- [x] plugin.json declares the sampo MCP server; the server starts from the plugin and lists card_find and card_call; a sensitive project still serves nothing — verify with `python3 plugin/tests/run.py test_mcp -k PluginManifest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: manifest declares mcpServers.sampo with the right command; tools/list from that command includes card_find and card_call
2. [x] add the mcpServers entry; update mcp.py's docstring and MASTER.md (registration is now automatic, off via a project flag)
3. [x] check the server's start cost (it starts once per session): python import time under 300 ms or lazy-load
## Resume here
## Docs impact
plugin/lib/sampo/mcp.py docstring, docs/map/ops-1.md, README.md MCP section
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_mcp -k PluginManifest 2>&1 | tail -15` → ✗ exit 1 · Ran 3 tests in 5.1s (1 jobs, 16 at a time; slowest: PluginManifest 0s; cpu 4.4 s) / FAILED (1 classes: test_mcp.PluginManifest) [ran] [tree 2bb32ada2438] [world c30dcdb9a4] (2026-11-22T16:21:02Z)
- (step 1) `python3 plugin/tests/run.py test_mcp -k PluginManifest` → ✗ exit 1 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: PluginManifest 0s; cpu 1.1 s) / FAILED (1 classes: test_mcp.PluginManifest) [ran] [tree 2bb32ada2438] [world c30dcdb9a4] (2026-11-22T16:21:06Z)
- (step 2) `python3 plugin/tests/run.py test_mcp -k PluginManifest` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: PluginManifest 1s; cpu 1.5 s) / OK [ran] [tree d450893e9c77] [world c30dcdb9a4] (2026-11-22T16:22:10Z)
- (step 3) `python3 plugin/tests/run.py test_mcp -k test_the_server_starts_fast` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: PluginManifest 0s; cpu 1.2 s) / OK [ran] [tree d450893e9c77] [world c30dcdb9a4] (2026-11-22T16:22:12Z)
- (ac 1) `python3 plugin/tests/run.py test_mcp -k PluginManifest` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: PluginManifest 1s; cpu 1.4 s) / OK [ran] [tree d450893e9c77] [world c30dcdb9a4] (2026-11-22T16:22:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d450893e9c77] (2026-11-25T23:51:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d450893e9c77] (2026-11-25T23:51:51Z)
- (ac 1) `python3 plugin/tests/run.py test_mcp -k PluginManifest` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: PluginManifest 1s; cpu 1.5 s) / OK [ran] [tree 399996541107] [world c30dcdb9a4] (2026-11-26T00:06:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53202d206)` → as recorded before the merge, after lane tip 53202d206 [tree 399996541107] (2026-11-26T00:06:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53202d206)` → as recorded before the merge, after lane tip 53202d206 [tree 399996541107] (2026-11-26T00:06:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53202d206)` → as recorded before the merge, after lane tip 53202d206 [tree 399996541107] (2026-11-26T00:06:32Z)
## Log
- 2026-11-22T16:19:44Z created
- 2026-11-22T16:19:47Z set priority=urgent
- 2026-11-22T16:20:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5885.builder.md
- 2026-11-22T16:20:33Z focused
- 2026-11-22T16:20:33Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T16:24:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:08:27Z merged worktree-agent-a44ff56844a1c6d4d in merge train
- 2026-11-26T00:06:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T00:07:13Z done
- 2026-11-26T00:07:13Z land: close commit pending
- 2026-11-26T00:07:46Z committed 6941cc5e4 (1 file)
- 2026-11-26T00:07:57Z land: close committed
- 2026-11-26T00:07:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a44ff56844a1c6d4d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5603 [FEATURE M, done, 3 steps] `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session… — lesson: A read-only server should answer disco…
- decision 2026-11-22: [outward] Ship Sampo's read-only MCP server (cards, do) in the plugin manifest (T-5885) instead of leaving registration as a manual step
- T-5607 [FEATURE M, active, 4 steps] A prompt that names an existing large source file arrives with that file's outline (at…
- T-5604 [FEATURE M, active, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The plugin manifest now ships the sampo MCP server, so Claude Code sessions and builders get card_find, card_call and do as deferred tools with no manual registration (T-5885).
TITLE: Ship the sampo MCP server in the plugin manifest (T-5885)
LESSON: A capability that exists but needs a manual registration step is not shipped; put it in the manifest and test the manifest's own command.
NUMBERS: server start plus tools/list: about 0.1 s (timed with `time`, bar 300 ms)
DOCS: plugin/lib/sampo/mcp.py docstring, docs/map/ops-1.md, README.md MCP section
## Measurements
server start plus tools/list: about 0.1 s (timed with `time`, bar 300 ms)
## Lessons
- A capability that exists but needs a manual registration step is not shipped; put it in the manifest and test the manifest's own command.
## Files touched
- plugin/.claude-plugin/plugin.json
- plugin/lib/sampo/mcp.py
- plugin/tests/test_mcp.py
