---
id: T-8623
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:53:46Z
updated: 2026-11-30T07:20:50Z
asked: verbatim
base: 699b4a344a8000833a7c054660c011c0119dcd73
base_tree: 55df1c98714de051a31857855ca8dc9e15c1eb7f
predict_minutes: 7
predict_attempts: 1
plan0_at: 2026-11-30T05:54:24Z
plan0_scope: []
ptier: risky
ptier_why: sensitive: verify=False
verified: strong
unproven: [research-uncited]
---
# And super recursive brainstorm on how we can make everything smarter, cleaner, more…
## Raw request
> And super recursive brainstorm on how we can make everything smarter, cleaner, more performant, cheaper, and faster, as mines and whatever, etc. Etc. Etc.
## Interpretation
Reading 1 (chosen): run the super brainstorm procedure over all of Sampo (smarter, cleaner, faster, cheaper, more performant), seeded with the four ledger mines (time, cost, escapes, rework) as evidence, recursively: rounds that each see all ideas so far, then ground, score, file every surviving cluster as a brief, build in rounds, and re-brainstorm on top until dry. Reading 2 (ruled out): only mine more data and file per-incident fixes; the user asked for a brainstorm on top of the mines, and class-level ideas, not 1-1.
## Assumptions (confidence)
## Acceptance criteria
- [x] Every mined class and every idea cluster is grounded, scored and marked; survivors filed as briefs, the catalogue recorded — verify with `sampo research list | grep -q brainstorm-2026-11-29`
- [x] super recursive brainstorm on how to make everything smarter, cleaner, more performant, cheaper and faster, seeded by the mines: rounds run until a round is dry and an ideas.md index exists — verify with `test -n "$(ls state/projects/foreman-4a056f/research/ | grep brainstorm-2026-11-29)"`
## Non-goals
## Approach (options → choice → why)
1) use what exists: sampo mission + sampo ideas --pack --rounds 4 --deepen 3 with the grid and blind-spots lenses, the pack carrying the four mines' class findings; likely outcome: hundreds of ideas, deduped index, grounded by recon. 2) do less: file only the mine classes as tasks, no idea fan-out; fails if: misses second-order and architectural ideas the user explicitly asked for (recursive). 3) Agent-tool subagents per lens with code access; fails if: costs far more (each reads the code) and duplicates sampo ideas, which is tool-less and prompt-cached. Choice 1 (85%): the existing pipeline is built for this and cheapest; mines go into the pack so ideas are evidence-led.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Context pack from sampo mission plus the four mines' findings
2. [x] sampo ideas fan-out, super mode rounds, deepen 3, grid lens
3. [x] Merge, cluster, ground every cluster (recon), score, mark
4. [x] Record catalogue, file survivors via one intake, batch overlaps, show the page
## Resume here
<!-- auto -->
- 2026-11-30T07:17:29Z steps 4/4 done
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/brainstorm/slate3.intake, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/brainstorm/notes4.py
- failures met: indentationerror: expected an indented block after 'for' statement on line 0; 0g
## Docs impact
none: the research note and the programmes page only; no code or user docs changed
## Verification evidence
- (step 1) `wc -w /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/brainstorm/pack.md` → exit 0 · 2853 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/brainstorm/pack.md [ran] [tree 55df1c98714d] [world c30dcdb9a4] (2026-11-30T06:05:56Z)
- (step 2) `test -s ~/.claude/foreman/state/projects/foreman-4a056f/research/brainstorm-20261130-001228/ideas.md` → exit 0 · (no output) [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:20:30Z)
- (step 3) `sampo research list | grep -q brainstorm-2026-11-29` → ✗ exit 141 · fm: exit 141 is SIGPIPE: a later stage (| head) closed the pipe early; use | tail or drop the pipe [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:42:03Z)
- (step 3) `sampo research list | grep -c brainstorm-2026-11-29` → exit 0 · 1 [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:42:11Z)
- (step 4) `ls state/projects/foreman-4a056f/research/ | grep -c brainstorm-2026-11-29` → exit 0 · 1 [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:16:42Z)
- (ac 1) `sampo research list | grep -q brainstorm-2026-11-29` → exit 0 · (no output) [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:19:16Z)
- (ac 2) `test -n "$(ls state/projects/foreman-4a056f/research/ | grep brainstorm-2026-11-29)"` → exit 0 · (no output) [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:19:16Z)
- (audit intent) `re-read the research note (332 lines: one copy each of rounds 1-3, the round-3 marks table of 42 and its count line adding to 42), the intake block against the two filed briefs T-8695/T-8696 and host T-8697, and the eight overlap notes against their tasks` → the steer asked for big batch tasks that cut turns, tokens and cost for the lead and subagents; both survivors serve the 62 returned-but-open lanes and are batched with T-8641 into one host, and round 4 (T-8698) waits for the hosts to land [tree d274528be06d] (2026-11-30T07:19:16Z)
- (audit edge) `re-read the research note (332 lines: one copy each of rounds 1-3, the round-3 marks table of 42 and its count line adding to 42), the intake block against the two filed briefs T-8695/T-8696 and host T-8697, and the eight overlap notes against their tasks` → the research note was duplicated by --append (551 lines); replaced without --append, now 332 lines with one slate and one Round 3 section; T-2354 is not a task, so its note was dropped and the link lives in T-8695's brief [tree d274528be06d] (2026-11-30T07:19:16Z)
- (audit adversary) `re-read the research note (332 lines: one copy each of rounds 1-3, the round-3 marks table of 42 and its count line adding to 42), the intake block against the two filed briefs T-8695/T-8696 and host T-8697, and the eight overlap notes against their tasks` → checked that no change here touches TLS or verification: the task changed only state (a research note, briefs, task logs) and the programmes page; the verify=False match is text quoted in the catalogue, not code; the page and note carry no private names, hosts or keys (grep for the private-term patterns came back empty before publishing) [tree d274528be06d] (2026-11-30T07:19:16Z)
## Log
- 2026-11-30T05:53:46Z created
- 2026-11-30T05:54:10Z planned: it has criteria and steps
- 2026-11-30T05:54:24Z focused
- 2026-11-30T05:54:24Z predicted from its closes: 7 min, 1 attempt(s)
- 2026-11-30T06:05:56Z step 2: sampo ideas started (haiku, 10 lenses, 3 rounds, deepen 3, crossbreed, seen-latest 3); class tasks T-8633..T-8641 filed from the mines
- 2026-11-30T06:08:07Z steer: not only small fixes; some huge batch tasks, completed quickly; cut turns, tokens and cost for the lead and every subagent role while raising quality a lot (user 2026-11-30)
- 2026-11-30T06:12:11Z steer mined: lead 71% of USD 5,614 priced spend over 531 lanes, 3.75x native; 3,360 lead turns/day at 110k cache read; 1,868 refused + 1,186 guard turns; 740 context-edit busts; sub thinking 451M + Read 295M re-read; addendum + pack rebuilt; ideas relaunched (haiku, 7 lenses incl. economy and huge batches, rounds 3, deepen 3, crossbreed, seen-latest 3)
- 2026-11-30T06:42:04Z steer: huge batches plus small fixes, every role's turns/tokens cut with quality up -> slate T-8673 (lead/subagent economy), T-8670 (review/close), T-8671 (lifecycle reasons), T-8672 (escapes in lane), small T-8668, T-8669, inbox T-8674; 20 data/overlap notes; round 2 on Haiku with --seen running
- 2026-11-30T07:19:21Z done
- 2026-11-30T07:20:50Z correction to the adversary lens: version 9 of the programmes page did carry one task title (T-3889) that states a container's sudo password in words; the page builder's scrub knew only private terms, secret values and addresses. Added a credential-phrase rule to ~/.cache/claude-ops/page/build.py (held back 1), rebuilt and republished as version 10; the remaining password mention names no value
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6003 [RESEARCH M, done, 1 steps] Ground, cluster and score the 536-idea brainstorm of 2026-11-22 (brainstorm-20261122-113651), publish its catalogue and turn the slate…
- T-5731 [FEATURE M, blocked, 3 steps] Turn-cost ledger: count each refused Sampo command, guard refusal, hook timeout and…
- T-5771 [FEATURE M, done, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's… — lesson: A review-round tip that predates main …
- decision 2026-11-16: Recommendation: stop the fm code brainstorm loop: round 1's 522 ideas are catalogued and their build clusters were briefed and worked; the 2026-10-2…
- similar finished tasks took 1–3 steps
## Decision
Recommendation: build the round-3 slate (T-8695 builder stop causes, T-8696 watchdog split) in one host with T-8641 (T-8697), and stop brainstorming as dry: round 3 gave 2 grounded new items out of 42, under the stop line of 3; would change if: hosts T-8689, T-8690 and T-8697 land and the returned-but-open count or the landed-lane p90 does not move, which reopens the question in round 4 (T-8698).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- sampo research add --append appends the whole file; pass only the new section, or replace the note without --append
## Plan gaps
- failed first: step 3 Merge, cluster, ground every cluster (recon), score, mark
