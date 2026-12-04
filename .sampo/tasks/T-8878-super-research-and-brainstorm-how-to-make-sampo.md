---
id: T-8878
type: RESEARCH
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/research.py, plugin/tests/test_research.py, plugin/tests/test_research_rigor.py, plugin/skills/library/cards/practice/brainstorming-lenses.md, plugin/tests/test_brainstorm_skill.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-30T16:07:19Z
updated: 2026-11-30T19:45:28Z
asked: verbatim
base_note: Calibration: this plan states Choice 75% where RESEARCH M closes (46) held on the first finish 100% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
base: e9cbbde0574cd7bf19719156a220da8f316fe622
base_tree: 95badec62d148bde18e8bbd508f75fff598eb93a
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-30T16:16:25Z
plan0_scope: []
predict_noted: 2026-11-30T17:17:32Z
plan_verify: [python3 plugin/tests/run.py test_lanes -k Cache, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
builder_model: haiku
review_tree: a691c33efa10
changes_asked: afa391b929214d9ea
changes_asked_at: 2026-11-30T19:20:58Z
changes_asked_tree: 95badec62d14
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [research-uncited]
builder_returned: 2026-11-30T19:35:56Z
returned_tip: 3d8f9ef76185e37fdd9635257d5a6359ca10bdce
reviewed_tip: 3d8f9ef76185e37fdd9635257d5a6359ca10bdce
accepted_tip: 3d8f9ef76185e37fdd9635257d5a6359ca10bdce
accepted_at: 1796067435.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T19:45:23Z
---
# Super research and brainstorm how to make Sampo's intelligence and quality far higher…
## Raw request
> RESEARCH: super research and brainstorm how to make Sampo's intelligence and quality far higher than frontier models (Opus, Fable) using local models like the 27B on the LAN box, without raising cost or cutting speed — user's words: 'super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like qwen 3.8:27b'
## Interpretation
Reading 1 (chosen): raise Sampo's system-level outcome per task (right first time, landed, no escaped bug) above one bare frontier session on the same task, at equal or lower cost and wall time, using verifiers, selection, search, memory and learning from Sampo's own ledger, with local models where measured parity holds. Reading 2 (ruled out as literal): swap Opus or Fable for the 27B LAN model and have it out-reason them call for call; measured 4 of 88 exam scenarios and an 89.1% parse rate, and published 32B results only approach frontier with heavy test-time compute, so the honest target is the system, not the single call.
## Assumptions (confidence)
## Acceptance criteria
- [x] Super research and brainstorm of Sampo's intelligence and quality saved as one catalogue note, every cluster grounded and scored build or skip — verify with `sampo research show brainstorm-20261130-intelligence`
- [x] Way smarter than frontier models like Opus and Fable with local models: the note has a Frontier claim section with measured local numbers, published evidence and how Sampo will measure it — verify with `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim'`
- [x] The build slate is filed as tasks, each naming its cost and speed effect — verify with `sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+'`
## Non-goals
## Approach (options → choice → why)
1) use what exists: rerun sampo ideas with the default lenses on the mission pack only; likely outcome: generic ideas that repeat the 2026-11-04 model brainstorm. 2) do less: file only the five levers the small-model-uplift note backs (hybrid verifiers, best-of-N with selection, own-trajectory verifier, Agentless pipeline, tree search); fails if: misses Sampo-specific levers (ledger, cards, reviews, exam) and the user asked for super. 3) super brainstorm: mission pack plus measured local results and the published levers, sampo ideas --rounds 4 with lenses for verifiers and selection, test-time compute, learning from the ledger, memory and context, orchestration, cost and speed guard, bold bets; ground every cluster, score, file the slate; likely outcome: a grounded catalogue with an honest frontier claim. Choice 3 (75%): the user asked for super research, the evidence note is already done, and Haiku children keep the fan-out cheap.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, docs/map/ops-3.md, CHANGELOG.md; past FIXes T-5845, T-6449, T-6756, T-6896, T-7334.
## Execution prompt
## Steps
1. [x] Context pack: mission pack plus the lead's additions (measured local results, published levers, constraints)
2. [x] Fan out: sampo ideas --rounds 4 with lenses for verifiers, test-time compute, ledger learning, memory, orchestration, cost guard, bold bets, grid; read ideas.md
3. [x] Ground every cluster (MASTER.md, code, recall, canary), score, save brainstorm-20261130-intelligence with a Frontier claim section, intake the slate, inbox the rest
4. [x] Show the catalogue as a private artifact checklist, decide, self-audit and close
## Resume here
<!-- auto -->
- 2026-11-30T19:20:03Z step 4/4: Show the catalogue as a private artifact checklist, decide, self-audit and close
- git: foreman/T-8878; 0 uncommitted
- touched since last checkpoint: ~/.cache/claude-ops/t8878/note.md
- failures met: sampo: running the lane's own plugin at t-0; ls: cannot access 't-0': no such file or directory; ugrep: warning: t-0.md: no such file or directory
## Docs impact
none: the change is the research note (sampo research store), no repo docs; no doc page made
## Verification evidence
- (step 1) `wc -w /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/t8878_pack.md` → exit 0 · 2941 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/t8878_pack.md [ran] [tree 3c4656d9b4ee] [world c30dcdb9a4] [rewound] (2026-11-30T16:16:48Z)
- (step 1) `grep -q 'Measured so far' /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/t8878_pack.md && grep -q 'Published levers' /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/t8878_pack.md && grep -q 'Constraints every idea' /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/t8878_pack.md && echo pack-ok` → exit 0 · pack-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:17:19Z)
- (step 2) `test -s ~/.claude/foreman/state/projects/foreman-4a056f/research/brainstorm-20261130-101713/ideas.md && grep -c '^' ~/.claude/foreman/state/projects/foreman-4a056f/research/brainstorm-20261130-101713/ideas.md` → exit 0 · 670 [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:17:19Z)
- (step 3) `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim' && sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+' && echo note-ok` → exit 0 · note-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:17:23Z)
- (ac 1) `sampo research show brainstorm-20261130-intelligence >/dev/null && echo saved` → exit 0 · saved [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:17:23Z)
- (ac 2) `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim' && echo frontier-ok` → exit 0 · frontier-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:17:24Z)
- (ac 3) `sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+' && echo filed-ok` → exit 0 · filed-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:17:25Z)
- (ac 1) `sampo research show brainstorm-20261130-intelligence | grep -c '^| C[0-9]* .*Build\|Skip' | grep -qx 26 && echo all-26-scored` → ✗ exit 1 · (no output) [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:22:56Z)
- (ac 2) `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim' && sampo research show brainstorm-20261130-intelligence | grep -q '62.3%' && echo frontier-ok` → exit 0 · frontier-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:22:57Z)
- (ac 3) `sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+' && echo filed-ok` → exit 0 · filed-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:22:58Z)
- (ac 1) `sampo research show brainstorm-20261130-intelligence | grep -cE '^\| C[0-9]+ .*\| (Build|Skip)' | grep -qx 26 && echo all-26-scored` → exit 0 · all-26-scored [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:23:04Z)
- (step 3) `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim' && sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+' && echo note-ok` → exit 0 · note-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:23:05Z)
- (step 4) `sampo research show brainstorm-20261130-intelligence | grep -cE '^\| C[0-9]+ .*\| (Build|Skip)' | grep -qx 26 && grep -c 'T-8878' ~/.claude/foreman/state/projects/foreman-4a056f/decisions.md | grep -qE '^[1-9]' && echo step4-ok` → exit 0 · step4-ok [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:23:36Z)
- (ac 1) `sampo research show brainstorm-20261130-intelligence` → exit 0 · - Public text names models by family and size only. / **What the lenses should produce:** concrete mechanisms, each with where it plugs into Sampo (which verb or stage: brief, build, review, fix, select, land), the outcome it moves, the evidence, the cost math, and the cheapest experiment that would kill it. [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:24:27Z)
- (ac 2) `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim'` → exit 0 · (no output) [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:24:27Z)
- (ac 3) `sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+'` → exit 0 · (no output) [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:24:27Z)
- (audit intent) `intent, adversary and edge lenses via one sampo:fm-reviewer pass (changes needed, all fixed in the note) and a self-check of the criteria` → changes needed in round 1, all 6 HIGH/MEDIUM items fixed in the note, re-checked [tree 95badec62d14] (2026-11-30T19:24:27Z)
- (audit adversary) `intent, adversary and edge lenses via one sampo:fm-reviewer pass (changes needed, all fixed in the note) and a self-check of the criteria` → one sandbox constraint added for generated inputs and tests [tree 95badec62d14] (2026-11-30T19:24:27Z)
- (audit edge) `intent, adversary and edge lenses via one sampo:fm-reviewer pass (changes needed, all fixed in the note) and a self-check of the criteria` → no code diff; catalogue counts and duplicate slate fixed [tree 95badec62d14] (2026-11-30T19:24:27Z)
- (ac 1) `sampo research show brainstorm-20261130-intelligence` → exit 0 · - Public text names models by family and size only. / **What the lenses should produce:** concrete mechanisms, each with where it plugs into Sampo (which verb or stage: brief, build, review, fix, select, land), the outcome it moves, the evidence, the cost math, and the cheapest experiment that would kill it. [ran] [tree a691c33efa10c2a0971557b78a5593c6c0329411] [world c30dcdb9a4] (2026-11-30T19:35:59Z)
- (ac 2) `sampo research show brainstorm-20261130-intelligence | grep -q 'Frontier claim'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-8878 [ran] [tree a691c33efa10c2a0971557b78a5593c6c0329411] [world c30dcdb9a4] (2026-11-30T19:35:59Z)
- (ac 3) `sampo research show brainstorm-20261130-intelligence | grep -Eq 'Filed: .*T-[0-9]+'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-8878 [ran] [tree a691c33efa10c2a0971557b78a5593c6c0329411] [world c30dcdb9a4] (2026-11-30T19:35:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a691c33efa10] (2026-11-30T19:37:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a691c33efa10] (2026-11-30T19:37:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a691c33efa10] (2026-11-30T19:37:12Z)
## Log
- 2026-11-30T16:07:19Z created
- 2026-11-30T16:16:12Z planned: it has criteria and steps
- 2026-11-30T16:16:23Z step 4 text: Publish the catalogue, decide, audit and close → Show the catalogue as a private artifact checklist, decide, self-audit and close
- 2026-11-30T16:16:25Z focused
- 2026-11-30T16:16:25Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-30T19:03:21Z paused: focus moved to T-9005
- 2026-11-30T19:15:18Z planning pass: scope plugin/lib/sampo/research.py, plugin/tests/test_research.py, plugin/tests/test_research_rigor.py, plugin/skills/library/cards/practice/brainstorming-lenses.md, plugin/tests/test_brainstorm_skill.py, CHANGELOG.md
- 2026-11-30T19:15:21Z lane: ~/.claude/foreman.lanes/T-8878 on foreman/T-8878
- 2026-11-30T19:15:21Z focused
- 2026-11-30T19:15:31Z rewind: the working files (tree 95badec62d14) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-30T19:15:37Z focused
- 2026-11-30T19:24:32Z done
- 2026-11-30T19:24:40Z committed 119c6e3810 (1 file)
- 2026-11-30T19:35:56Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T19:45:23Z merged foreman/T-8878 in merge train
- 2026-11-30T19:45:28Z lane removed: ~/.claude/foreman.lanes/T-8878
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-8623 [RESEARCH M, done, 4 steps] And super recursive brainstorm on how we can make everything smarter, cleaner, more… — lesson: sampo research add --append appends the…
- T-8697 [FIX L, done, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must not a…
- decision 2026-11-22: [cites: user steer 2026-11-22] No Claude-model benchmark or exam runs (Sonnet, Opus, Fable, plain Claude Code or Sampo-in-Claude-Code) until the use…
## Preflight
Changed in scope since this was planned (2026-11-30): CHANGELOG.md; re-ground the plan against them before editing
## Decision
Recommendation: build the nine slate tasks T-8991..T-8999 in their order (selection and ledger first, since they feed the rest); keep the frontier claim as a hypothesis until the user approves matched Claude-model runs; would change if: a shadow-lane parity result or the payback meter shows a feature costs more than it saves.
## Lessons
- Research notes need the same integrity pass as code: count the rows, re-match the sources, and check each claimed number against its own citation before filing tasks
