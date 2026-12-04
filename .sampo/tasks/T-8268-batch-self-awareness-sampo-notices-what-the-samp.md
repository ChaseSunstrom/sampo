---
id: T-8268
type: FEATURE
tier: L
status: blocked
priority: urgent
scope: [plugin/agents/fm-builder.md, plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/selfaware.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/userwords.py, plugin/templates/standing-intent.md, plugin/tests/run.py, plugin/tests/test_callcards.py]
depends_on: []
source: user
created: 2026-11-29T23:24:54Z
updated: 2026-12-03T12:51:11Z
asked: derived
batch: [T-3123, T-5568, T-6123, T-6302, T-7106, T-7299, T-7726, T-8204]
plan_verify: [python3 -I -m pytest -q plugin/tests/test_lanes.py plugin/tests/test_hooks.py, python3 -I -m pytest -q plugin/tests/test_standing_directions.py, python3 -I -m pytest -q plugin/tests/test_userwords.py, python3 -I plugin/tests/run.py, python3 -m pytest plugin/tests/test_lane_brief.py -q, python3 -m pytest plugin/tests/test_lane_overlap.py -q, python3 -m pytest plugin/tests/test_misses_catches.py -q, python3 -m pytest plugin/tests/test_self_aware.py -q, python3 -m pytest plugin/tests/test_selfcheck.py -q, python3 plugin/tests/run.py test_callcards, python3 plugin/tests/run.py test_cards_at_prompt]
inferred_deps: [T-6604, T-6612]
inferred_why: T-6604: named in its request; T-6612: named in its request
rival_at: 2026-12-02T16:28:57Z
rival_split: true
planned_by: run-plan
---
# Batch: Self-awareness: Sampo notices what the …; Sampo catches asks before the user make…; Sampo code (the headless har…
## Raw request
> T-3123: Self-awareness: Sampo notices what the user would otherwise point out: a miss ledger from the user's pointing-out messages, turn-end self-checks per miss class, and a next-ask review at each task boundary
> T-5568: Sampo catches asks before the user makes them (the user, 2026-11-21: 'How come I had to give you all of those steers ... I thought thats part of sampos self awareness, not specific to this repo'; sampo misses shows 0 catches in 30 days): (1) outcome monitors with targets that run each session and at each Stop: accept-to-merge latency, tokens and context per turn and per landed change, builder rework rounds, CPU; a regression captures a task and leads the Next line; (2) a used-or-dead check for every feature (calling cards had 0 recorded calls); (3) a one-step-past pass at intake: what the change shifts (cost to a pricier model, latency, who does the work) and the user's likely next ask, filed when it holds; (4) misses counts every steer (today 5 recorded of about 8); measured by catches per week
> T-6123: FEATURE: sampo code (the headless harness, used for local-model runs) compresses tool results in its own request builder with the same shrinkers, before they enter the context. It keeps each original under the run's state and offers a retrieve tool that returns it by id, since prefill on the 2-slot local endpoint caps local throughput. The run records tokens sent with and without compression, and sampo cost --per-lane shows them.
> CONTEXT: the user (2026-11-22) asked whether Headroom (an Apache-2.0 context compression layer for agents, github.com/headroomlabs-ai/headroom) would be useful in Sampo or is already covered. Headroom compresses tool outputs before they reach the model: JSON arrays (SmartCrusher, 60-95% claimed), logs, code by AST and prose by a small local model, with the originals kept for a retrieve tool. It runs as a library, a proxy or an MCP server, and claims about 20% fewer tokens on coding agents. Sampo already covers part of it: compact-output (T-0783) cuts Bash outputs over 6,000 chars to head, failure lines and tail, and saves the full text; T-6064 stops re-reads of unchanged files; terse rules; the lesson and friction loop (T-6109); cache-bust costing (T-1820). Not adopted as a proxy: it would sit in the API auth path, its prose model would run on this machine (no local models here), and rewriting history can bust the prompt cache. The parts worth taking are its deterministic shrinkers and putting compression in Sampo's own headless client.
> DONE-WHEN: a stub local endpoint receives the compressed tool result, a retrieve call returns the original byte for byte, and the run records the before and after token counts :: python3 plugin/tests/run.py test_code -k ToolResultCompress
> T-6302: T-5513 follow-ups for conflict prevention at scale: hot_files reads the new lane_stop files (no double count with lane_conflict); sampo lane brief T-N checks cross-lane overlap like --ready; a multi-id train's left-out lanes write lane_stop; clash_files keeps the structured file list, not a parse of the cut reason string
> T-7106: Build the standing-direction checks: plugin/tests/test_standing_directions.py, one runnable check per direction recorded in T-6611 (GIL design constraint T-3136; direction from all user messages T-3838; no 5-hour window for CC T-3848; full surface sweep T-3863; UI quality T-3894; conflict prevention T-5510; Sampo-wide not Claude Code-only T-5773; 10x cheaper cost goal T-6059). Each T-6611 decision's --check points here until it lands. Read T-6604, T-6612, T-6614 first (overlap).
> T-7299: Land the uncommitted leftover of T-6158's lane: bus.py, hooks.py, lanes.py, fm-builder.md hunks (patch saved)
> T-7726: Merged lanes with uncommitted work stay forever (T-4240 T-4543 T-4575 T-5732 T-5906 T-6698, 12 of 80 hand-close lines on 2026-11-28): the land should save the uncommitted diff as a patch on a follow-up task (as T-7298/T-7299 were filed by hand), then remove the lane, so no lane waits on a hand chore
> T-8204: CONTEXT: the user 2026-11-29 asked how much calling cards have been used and how much they helped. Measured: 43 callcard calls ever (25 lead cli, 0 builder, harness, mcp or smith), none since 2026-11-27; stack cards 640 injections, 6 of 1,227 fired in 7 days; three local-model benches all not proven (T-3160 1/10 vs 0/10, T-3181 3/30 vs 4/30, T-4838 11/30 vs 10/30, tokens up on 5 of 7 repos). Builders get card output preloaded in the brief (T-5605 card line, T-5682 outline and callers), which has never been measured. cost.py _by_effort (:2585) is the per-arm template: per_lane tokens, outcomes._first_finish, lanes.rounds_all. NEVER: hold out a SECURITY, urgent or pipeline-fix lane; NEVER run a Claude bench or exam: real lanes only. The holdout stops itself once each arm has 40 landed lanes, and the report gives a sign-test p.
## Interpretation
Reading 1: one batch of the eight members (T-3123, T-5568, T-6123, T-6302, T-7106, T-7299, T-7726, T-8204): one plan read, one gate run, one review and one commit, each member keeping its own criteria. Reading 2: eight lanes; ruled out because the miss ledger, misses and cards code overlap in selfaware.py and lanes.py. Chosen: Reading 1.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7726: a merged lane's uncommitted diff is saved as a patch on a follow-up task before the lane is removed — verify with `python3 plugin/tests/run.py test_lanes -k uncommitted_patch_saved`
## Non-goals
## Approach (options → choice → why)
1. Reuse what exists: each member changes its own module, with its test written first and run alone per step: T-3123 miss ledger and turn-end checks (selfaware.py, miss.py); T-5568 auditor and eval cases (selfcheck.py, selfgate.py); T-6123 tool-result compression in the code harness with a retrieve tool; T-6302 hot_files and lane_stop in lanes.py and lane_overlap.py; T-7106 test_standing_directions.py; T-7299 the saved T-6158 patch against trunk; T-7726 saves a merged lane's uncommitted diff as a patch on a follow-up task before the lane is removed; T-8204 the held-out card arm in the lane brief and sampo cost --by-cards. Fails if: the held-out arm (T-8204) and the auditor (T-5568) read one snapshot and one change moves the other's numbers, which the by_cards test catches only at close. 2. Do less: ship the state readers, the card holdout and the lane patch save (T-8204, T-6302, T-7726), and defer the local-model replay (T-5568 eval cases, T-6123) as follow-ups; likely outcome: the measurable parts land, the replay work waits. 3. Testable members first: Likely outcome: each member red test fails before its fix and the batch tests pass after; fails if: a fix breaks a shared test the per-step -k run does not reach, which the close catches. T-8204 and T-6302 (fixtures), then T-7726 and T-7299, then T-3123 and T-7106, then T-5568 and T-6123 last. Choice 3 (45%): the testable members land first and each is its own commit; option 2 is the fallback if the auditor replay misses its cost target at the first check.
## Risks and rollback
A lane-brief change touches every builder brief, so the held-out arm must keep SECURITY, urgent and pipeline-fix lanes out of the hold. The patch save in T-7726 runs for every merged lane with uncommitted work, so it must never drop a diff it cannot save. The compression change (T-6123) runs on the local-model path only. Rollback: revert the lane's merge commit; each member is its own commit inside the batch.
## Execution prompt
## Steps
1. [ ] T-3123: part 1: the miss ledger and classes (test-first)  <- CURRENT
2. [ ] T-3123: part 2: the turn-end checks per class
3. [ ] T-3123: part 3: the boundary review from the predictor
4. [ ] T-5568: children T-5709 (targets, usage run-out acts), T-5710 (dead features, cards real calls), T-5711 (spend gate), T-5712 (misses and catches); the promised-fix reader is captured as a follow-up; then read sampo misses for a week and compare catches
5. [ ] T-6123: Sampo code (the headless harness, used for local-model runs) compresses tool results in…
6. [ ] T-6302: Read the lane_stop and lane_conflict writers and the hot_files reader in plugin/ to find where file counts come from.
7. [ ] T-6302: Make hot_files read the lane_stop files and dedupe them against lane_conflict entries so each file is counted once.
8. [ ] T-6302: Make the sampo lane brief T-N path run the same cross-lane overlap check that --ready uses, and warn on any open lane that edits the same files.
9. [ ] T-6302: Make a multi-id train's left-out lanes write a lane_stop record.
10. [ ] T-6302: Make clash_files take the structured file list from the lane_stop record instead of parsing the cut reason string.
11. [ ] T-6302: Add the BriefOneOverlap and HotFilesStop tests to test_lanes and run both verify commands.
12. [ ] T-7106: Read T-6604, T-6612, T-6614 and the T-6611 decisions for the eight directions
13. [ ] T-7106: Write test_standing_directions.py with one failing check per direction
14. [ ] T-7106: Implement each check against the source named for it
15. [ ] T-7106: Register the module in plugin/tests/run.py
16. [ ] T-7106: Run python3 plugin/tests/run.py test_standing_directions until all eight pass
17. [ ] T-7299: read ~/.cache/claude-ops/patches/T-6158-leftover.patch against trunk; keep the hunks trunk lacks, test-first; then remove the old lane .claude/worktrees/agent-a76b40cf13e605892
18. [ ] T-7726: Merged lanes with uncommitted work stay forever (T-4240 T-4543 T-4575 T-5732 T-5906…
19. [ ] T-8204: test first: seeded ledger and brief fixtures for both criteria
20. [ ] T-8204: hash-chosen arm in the brief builder, the lane_cards event, the skip list and the 40-per-arm stop
21. [ ] T-8204: sampo cost --by-cards from _by_effort's sources, plus a docs line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:24:54Z created
- 2026-12-02T16:57:37Z planning pass: wrote dissent from one model call
- 2026-12-03T12:51:11Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** the pasted block is a task backlog, and the one with a DONE-WHEN is T-6123. That means compression of tool results inside the `sampo code` headless client, a retrieve-by-id tool, per-run before/after token counts, and a `sampo cost --per-lane` column. It is verified by `plugin/tests/…
- Build every listed task (T-3123, T-5568, T-6302, T-7106, T-7299, T-7726) in one pass. Most are independent of each other and of T-6123, and T-5568 and T-3123 are large product items, so this is unlikely to be the intent.
- The CONTEXT paragraph is the actual ask: decide whether to adopt Headroom. It already concludes "no proxy, take the deterministic shrinkers", which folds back into reading 1.
- T-7106 and T-7726 are the real target. They touch lane and land code (`plugin/lib/sampo/lanes.py`, `train.py`), and T-6123 is only context.
Approaches:
- **Shared shrinker module:** pull the T-0783 compact-output shrinkers (the head, failure lines and tail logic, probably in `hooks.py`) into a small pure module. Both the Bash hook and the `sampo code` request builder import it, so there is one implementation.
- **Compress once at append time:** when a tool result enters the message list, shrink it, write the raw bytes to `<run state>/originals/<id>`, and put the id and a marker in the compressed text. Later turns resend the stored compressed string, so the prefix stays stable for the 2-slot endpoint's cac…
- **Retrieve tool:** add a `retrieve(id)` entry to the harness tool schema and dispatcher. It reads the stored file as bytes and returns it, and it is exempt from compression.
- **Token accounting:** the run record stores `tokens_raw` and `tokens_sent` per call and in total. `cli.py`'s cost `--per-lane` aggregates them. Use one counting function for both numbers so the comparison is fair.
Failure modes:
- **Retrieve loop:** if the retrieve result passes through the shrinker, the model gets a compressed copy of the original and asks again. The byte-for-byte DONE-WHEN then fails, so the retrieve path must bypass compression.
- **Not byte-exact:** storing the original after decode, strip or newline normalization breaks the identity check. Write the raw bytes before any shrinking, and open files in binary mode.
- **Recompression each turn:** if the request builder re-shrinks history on every call, output can differ between turns, which busts the prefix cache. That would erase the prefill saving T-6123 exists to get.
- **Stub test passes vacuously:** if the `ToolResultCompress` fixture output is under the shrink threshold, the stub receives the uncompressed text. Likewise, `cost --per-lane` can crash or double count on older runs that lack the new token fields.
## Dissent
- [x] rival reading: **Likeliest:** the pasted block is a task backlog, and the one with a DONE-WHEN is T-6123. That means compression of tool results inside the `sampo code` headless client, a retrieve-by-id tool, per-run before/after token counts, and a `sampo cost --per-lane` column. It is verified by `plugin/tests/… — answered: rejected: the brief names eight members as one batch, so the backlog reading would drop seven of them. T-6123 keeps its own criterion and its per-run token counts inside the batch. for: rival reading…
- [x] rival reading: Build every listed task (T-3123, T-5568, T-6302, T-7106, T-7299, T-7726) in one pass. Most are independent of each other and of T-6123, and T-5568 and T-3123 are large product items, so this is unlikely to be the intent. — answered: rejected: the batch stays one plan read and one gate run, as Reading 1 says. The rival's concern that T-5568 and T-3123 are large is handled by one commit per member and by option 2 as the fallback, …
- [x] rival reading: The CONTEXT paragraph is the actual ask: decide whether to adopt Headroom. It already concludes "no proxy, take the deterministic shrinkers", which folds back into reading 1. — answered: adopted: the CONTEXT decision is taken as the T-6123 member. Headroom is not adopted as a proxy, and the deterministic shrinkers are built in the code harness, which matches Reading 1. for: rival rea…
- [x] rival approach: **Shared shrinker module:** pull the T-0783 compact-output shrinkers (the head, failure lines and tail logic, probably in `hooks.py`) into a small pure module. Both the Bash hook and the `sampo code` request builder import it, so there is one implementation. — answered: adopted: one shared pure module keeps the T-0783 head, failure-line and tail shrinkers, so the Bash hook and the `sampo code` builder cannot drift apart. T-6123 asks for the same shrinkers in both pl…
- [x] rival approach: **Compress once at append time:** when a tool result enters the message list, shrink it, write the raw bytes to `<run state>/originals/<id>`, and put the id and a marker in the compressed text. Later turns resend the stored compressed string, so the prefix stays stable for the 2-slot endpoint's cac… — answered: adopted: shrink at append time, keep the raw bytes under the run state at originals/<id>, and resend the stored compressed string on later turns. That keeps the prefix stable for the 2-slot endpoint'…
- [x] rival approach: **Retrieve tool:** add a `retrieve(id)` entry to the harness tool schema and dispatcher. It reads the stored file as bytes and returns it, and it is exempt from compression. — answered: adopted: a retrieve(id) entry in the harness schema and dispatcher returns the stored original as bytes. It is exempt from compression so that a retrieved result is not shrunk again. for: rival appro…
- [x] rival approach: **Token accounting:** the run record stores `tokens_raw` and `tokens_sent` per call and in total. `cli.py`'s cost `--per-lane` aggregates them. Use one counting function for both numbers so the comparison is fair. — answered: adopted: each run record stores tokens_raw and tokens_sent per call and in total, and `cli.py` cost --per-lane aggregates them. One counting function produces both numbers, so the with and without co…
