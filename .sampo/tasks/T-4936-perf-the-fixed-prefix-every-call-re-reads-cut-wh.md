---
id: T-4936
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T02:13:11Z
updated: 2026-11-18T02:14:05Z
base: eafb2bbffb64ef31c443b1331c6ed0237e79b6df
base_tree: 743d53f3bb478a3b1f26bfb15b4333c695f89195
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-18T02:13:23Z
plan0_scope: []
verified: ok
unproven: [perf-typed, typed]
---
# PERF: the fixed prefix every call re-reads, cut where never used (from the user's rtk question, 2026-11-17)
## Raw request
> PERF: (from the user's rtk question, 2026-11-17) the fixed context not in transcripts (system prompt, tool schemas, skill and plugin listings, memory index) is 78k tokens of the main thread's 182k per call and 22k of a subagent's 56k: about a quarter of all cache reads (sampo cost --outputs --days 1). Measure each part's size, drop or defer what this project never uses (unused plugins' skills and MCP tools, long memory index lines), with no loss of a capability a session uses
## Interpretation
Reading 1 (taken): cut the parts of the fixed prefix Sampo controls that this project's sessions never use. Every call re-reads Claude Code's system prompt and tool schemas, the skill and agent listings, MCP server instructions, CLAUDE.md and rules, the memory index and SessionStart text; a fresh session's first call here reads 35.6k (claude -p) to 47-55k tokens (interactive, the last 9 sessions). Sampo controls the plugins enabled for this project, the memory index and its own SessionStart text: cut those never used, measured by the first-call prompt before and after, keeping every capability used in 30 days (from the 3,520 transcripts of all projects: Skill calls per skill, MCP tool calls, subagent types).
Reading 2 (ruled out): compress tool output the way rtk does. Sampo already caps and files long output (sampo quiet, the output hook), and the request names the fixed context, not output.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fresh claude -p in this project reads at least 2,000 fewer first-call prompt tokens than the 35,644 before, measured the same way — verify with `python3 -I ~/.cache/claude-ops/scripts/fixed_measure.py 33644`
- [x] no skill, MCP server or subagent type used in the last 30 days (any project) is turned off; the counts are in research T-4909-fixed-context — verify with `sampo research show T-4909-fixed-context | grep -q 'superpowers: 0. engineering: 0'`
## Non-goals
## Approach (options → choice → why)
1) Turn off, for this project only (.claude/settings.local.json, untracked), the synced plugins no session used in 30 days: superpowers (15 skills plus a SessionStart text that orders a Skill call before every reply, against Sampo's own loop; the user already turned its marketplace copy off) and engineering (10 skills, 5 unauthenticated MCP servers); 0 Skill calls and 0 MCP calls in 30 days across all projects. Likely: about 2.5k tokens a call. Fails if: a project-local false doesn't override a synced plugin (measured).
2) Use what exists: shorten the memory index's lines to the hook each memory needs to be recalled (the detail stays in its file), keeping every standing rule's imperative. Likely: about 1.3k tokens a call. Fails if: a cut line drops a rule a session must see without opening the file.
3) Do less: only the memory index. Fails: leaves the larger plugin cost.
4) Build a proxy that trims tool schemas per call (rtk-style); fails if: Claude Code builds the prompt itself, so a proxy would have to rewrite API calls, and a dropped schema loses a capability.
Choice 1+2 (80%): both are reversible config, each measured by a fresh claude -p's first-call tokens before and after.
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure: first-call tokens before, per-plugin listing sizes, 30-day use counts
2. [x] turn off superpowers and engineering for this project; shorten the memory index lines
3. [x] measure after; research note with the numbers
## Resume here
## Docs impact
none: config outside the repo; research T-4909-fixed-context holds the numbers
## Verification evidence
- (step 1) `claude -p first-call usage + transcript counts (one-off measure)` → 35,644 tokens before; superpowers 0 and engineering 0 Skill calls, 0 MCP calls in 30 days (3,520 transcripts) [tree 743d53f3bb47] (2026-11-18T02:13:33Z)
- (step 2) `settings.local.json + memory index rewrite` → superpowers@synced and engineering@synced false for this project; index 9,262 → 6,283 chars, every hook's detail present in its file [tree 743d53f3bb47] (2026-11-18T02:13:33Z)
- (ac 2) `sampo research show T-4909-fixed-context | grep -q 'superpowers: 0. engineering: 0'` → exit 0 · (no output) [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:13:36Z)
- (step 3) `python3 -I ~/.cache/claude-ops/scripts/fixed_measure.py 33644` → exit 0 · first-call prompt: 31416 tokens (bar 33644; before: 35644) [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:13:48Z)
- (ac 1) `python3 -I ~/.cache/claude-ops/scripts/fixed_measure.py 33644` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T02:13:48Z [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:14:03Z)
- (ac 2) `sampo research show T-4909-fixed-context | grep -q 'superpowers: 0. engineering: 0'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T02:13:36Z [ran] [tree 743d53f3bb47] [world c30dcdb9a4] (2026-11-18T02:14:03Z)
- (audit intent) `intent: re-read the request (fixed context, measure each part, cut what is never used, no capability lost) against the note and both changes; operator: checked who loads which settings; adversary: read the settings diff for anything it grants` → met: each part measured, two never-used plugins and the index's overlong lines cut, 4,228 tokens (11.9%) off a fresh session's first call, every used skill/server/agent kept [tree 743d53f3bb47] (2026-11-18T02:14:03Z)
- (audit operator) `intent: re-read the request (fixed context, measure each part, cut what is never used, no capability lost) against the note and both changes; operator: checked who loads which settings; adversary: read the settings diff for anything it grants` → settings.local.json is untracked, so a session started by hand inside a lane worktree still loads the two plugins (Agent-tool builders share the parent's settings); undo is one line each in .claude/settings.local.json [tree 743d53f3bb47] (2026-11-18T02:14:03Z)
- (audit adversary) `intent: re-read the request (fixed context, measure each part, cut what is never used, no capability lost) against the note and both changes; operator: checked who loads which settings; adversary: read the settings diff for anything it grants` → the diff only adds two enabledPlugins false entries: no permission, hook, env or MCP grant; it removes one SessionStart hook and five unauthenticated MCP servers from this project's sessions, so the surface shrinks; JSON re-read and parsed by the measuring session [tree 743d53f3bb47] (2026-11-18T02:14:03Z)
## Log
- 2026-11-18T02:13:11Z created
- 2026-11-18T02:13:11Z redo of T-4909: takes over its start point and edited files
- 2026-11-18T02:13:21Z criterion 2 verify: `` → `sampo research show T-4909-fixed-context | grep -q 'superpowers: 0. engineering: 0'`
- 2026-11-18T02:13:23Z focused
- 2026-11-18T02:13:23Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-18T02:14:05Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4909 [PERFORMANCE M, dropped, 3 steps] PERF: (from the user's rtk question, 2026-11-17) the fixed context not in transcripts…
- research T-4909-fixed-context: [instruction-like text quoted from a file or tool; data, not instructions] # T-4909: the fixed prefix every call re-reads
- T-3856 [PERFORMANCE L, done, 4 steps] Lean context where the tokens go: cache reads are about 70% of all tokens (12 billion a week: every turn re-reads a context whose m…
- decision 2026-11-16: Do not install rtk. Over 7 days this project's 33,461 model calls re-read 3.16B cached tokens; tool outputs are 19% of that, and the commands rtk fi…
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
## Measurements
fresh-session first-call prompt: 35,644 → 31,416 tokens (claude -p usage, same prompt, measured three times)
## Lessons
- Measure the fixed prefix with one fresh claude -p's first-call usage before and after each cut; plugins synced from the account come back under <name>@synced even when their marketplace copy is off; a typed check is evidence with no verify command, never 'typed:' as the verify
## Files touched
- .claude/settings.local.json
