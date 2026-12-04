---
id: T-4902
type: RESEARCH
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:59Z
updated: 2026-12-03T18:35:12Z
---
# RESEARCH: the main thread re-reads 184K tokens per call on average (8519 calls, 1.57B of…
## Raw request
> RESEARCH: the main thread re-reads 184K tokens per call on average (8519 calls, 1.57B of 3.16B cache-read tokens in 7 days, half of all) against 64K for subagents: break the main context down by part (system prompt and tool schemas, skill and deferred-tool lists, hook context, summaries, tool outputs, my own text) and find what can leave it without losing what the next turn needs (T-4825; feeds T-3856)
## Interpretation
Reading 1 (chosen): the per-kind breakdown the request asks for already exists (sampo cost --outputs, T-4825/T-4830/T-6310: main avg context 116.8K per call over 7 days, down from 184K; 52.5K per call in named parts, 7.1K tool outputs, 57.2K not in transcripts). What is still blind is inside the two biggest named parts: 'main attachment: invoked_skills' (7.1% of all cache reads, 336M tokens, the largest main part) and the 'instructions' attachments (1.9% main, 2.3% sub) are one lump each, so nobody can say which skill body or which instruction file should leave or fork. So: split those two parts by source (skill name; instruction file path) in outputs_reread, show the top sources in the text and JSON, and use the table to capture the levers as tasks. Reading 2 (ruled out): redo the whole breakdown from scratch or trim the context by hand now; ruled out because T-6310 and T-6342 already built and enforced the part budgets, T-8661 already owns the skill listing, and trimming without a per-source number is a guess.
## Assumptions (confidence)
## Acceptance criteria
- [ ] invoked_skills and instructions attachments are split by source (skill name, file path) in the context re-read figures, the rows add up to their parent part, a compaction clears them, and no transcript text is kept — verify with `python3 plugin/tests/run.py test_cost -k ContextSources`
- [ ] sampo cost --outputs --json carries a sources list naming the top skills and instruction files by re-read tokens — verify with `set -o pipefail; sampo cost --outputs --days 7 --json | jq -e '.sources[0].source'`
## Non-goals
## Approach (options → choice → why)
Option 1: add a sources breakdown to outputs_reread: invoked_skills entries split by skill name (a 'skills' list of {name, content}), instructions by file path, each re-read like a part (counted again every call until a compaction), emitted as rows 'main skill: sampo:brainstorm' with reread tokens, share and invocation count, summing to the parent part. Likely outcome: the report names the 5 skill bodies and instruction files that carry most of the 336M re-read; the fork-or-trim list is read from it. Option 2: use-what-exists: read the existing parts table and guess from skill sizes on disk (du of plugin/skills). Likely outcome: wrong, because cost is body size times calls kept live, and an often-invoked small skill can outweigh a big rare one. Option 3: do-less: only write the findings from the current parts table into the task log. fails if: the largest part stays one lump, so no lever can be named and the research ends where it began. Option 4: replay transcripts in a one-off script outside the repo. fails if: nothing is kept, the number cannot gate or be re-read next week, and a repeated chore is the defect the user named. Choice 1 (80%): per-source rows are small (one more counter keyed by source, no transcript text kept), reuse the same live-count and compaction logic, and the table turns the research into captured, measured levers.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: ContextSources in plugin/tests/test_cost.py with a synthetic transcript (two invoked skills, one instruction file, a compaction between calls, a sub side) that expects per-source rows adding up to the parent part; red today  <- CURRENT
2. [ ] outputs_reread in plugin/lib/sampo/cost.py: key invoked_skills by each skill's name and instructions by file path (path basename relative to the repo only, never content), count re-read per source like a part, return a sources list (kind, source, reread_tokens, share_of_cache_read, calls kept live) ranked, top N in text and all in JSON
3. [ ] show the top sources under the parts in sampo cost --outputs text and run it on the last 7 days: NUMBERS of the five largest sources, before (one lump 336M) and after
4. [ ] read the table: for each of the top three levers (a skill body kept live after use, an instruction file re-sent to subagents, the compact summary) check whether a task already covers it (T-8661, T-8673, T-5601, T-6342) and sampo capture --source discovered each uncovered one with its measured share
5. [ ] log the findings in the task (sources table, what can leave, what the next turn still needs, captured ids) and close
## Resume here
## Docs impact
## Verification evidence
- (ac 2) `set -o pipefail; sampo cost --outputs --days 7 --json | jq -e '.sources[0].source'` → ✗ exit 4 · sampo: no Claude Code transcripts for this project at ~/.claude/projects/-home-~--cache-sampo-scratch-1000-foreman-4a056f-sampo-brief-5ml0f-75-wt / e.g.: sampo cost [ran] [world c30dcdb9a4] (2026-12-03T18:35:12Z)
## Log
- 2026-11-17T11:32:59Z created
## Follow-ups captured
