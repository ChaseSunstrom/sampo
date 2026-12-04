---
id: T-6200
type: RESEARCH
tier: M
status: done
priority: normal
scope: [research/kith-cost-postmortem.md, plugin/lib/sampo/cost.py, plugin/lib/sampo/session.py, plugin/data/model-prices.json, plugin/tests/test_cost.py, plugin/tests/test_session.py]
depends_on: []
source: user
created: 2026-11-23T05:57:31Z
updated: 2026-11-28T03:40:27Z
asked: derived
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-25T07:44:13Z
plan0_scope: []
review_tree: dac13eb9cd0a
predict_noted: 2026-11-25T08:09:21Z
ptier: trivial
ptier_why: docs only
plan_verify: [python3 -m pytest plugin/tests/test_cost.py -q, python3 -m pytest plugin/tests/test_session.py -q, python3 plugin/tests/run.py]
base: d4651f3d648add36c98c9954f6470ff03a6e0ab5
base_tree: 8e506d2560c870ba157f6f022654cba668822c35
builder_model: haiku
changes_asked: ae0981008cb41c5c5
changes_asked_at: 2026-11-28T02:04:16Z
changes_asked_tree: 5b68722f03df
verified: strong
unproven: [docs, research-uncited]
builder_returned: 2026-11-28T02:55:14Z
returned_tip: acf70928bd351ce82680c6ca77537bdc7d12ab91
pilot_outcome: exception
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), edge (refused: its Read or Grep was denied again, so it has no verdict, finding or
lane_stop: merged 2026-11-28T03:40:24Z
---
# Kith session cost post-mortem: mine kith's whole session (2.4 GB of transcripts) for where its usage went, fix each cause in Sampo for every repo, and keep kith stopped until those fixes land
## Raw request
> Kith session cost post-mortem: mine kith's whole session (2.4 GB of transcripts) for where its usage went, fix each cause in Sampo for every repo, and keep kith stopped until those fixes land
## Interpretation
Kith's lead session (one 631 MB transcript since 2026-11-12, plus 1,078 subagent transcripts, 2.4 GB) used a large share of the week's usage. Reading 1 (chosen): measure where its tokens went with Sampo's own transcript readers (sampo cost: by kind, --sessions, --outputs, --repeat-reads, --by-model, the turn triggers), add only the cuts those readers miss (hook context by hook, Stop-hook continues, compactions, Agent launches by model), rank the drivers by dollars at list price, and file one Sampo fix per driver that works for any repo. Reading 2: read the transcript by eye or with a model. Ruled out: 2.4 GB is too big to read and a model pass costs what we are trying to cut; the user's rule is that analyses reason over measured numbers, never guesses.
## Assumptions (confidence)
## Acceptance criteria
- [x] a report names kith's top cost drivers from its transcripts (tokens by kind, per verb/tool/hook/subagent model, repeated reads, idle turns), each with its share of the total and a filed task id — verify with `test -s research/kith-cost-postmortem.md`
- [x] kith's session is not restarted (resume script, watcher, drive) until this task and every task it files are done — verify with `grep -q 'kith stays stopped' ~/.cache/claude-ops/scripts/resume_at_reset.sh`
## Non-goals
## Approach (options → choice → why)
1) Sampo's readers first, one pass each at nice 19, then one small script for the gaps; the report gives each driver its share of the total and a filed task. Likely outcome: the drivers are context rent (big tool outputs re-read every turn), Opus lead turns that only relay or wait, and subagent model mix. 2) A new general `sampo cost --postmortem SESSION` verb that does all cuts in one pass. Fails now: it is a feature to build after we know which cuts matter; filed as a driver's fix if the readers miss too much. 3) Do less: only the top-line by kind. Fails: names no cause to fix. 4) Use what exists: cost.scan (tool result chars, turn triggers), outputs_reread, repeat_reads, --sessions cache busts, --by-model, model-prices.json. Likely outcome: most cuts come from these with no new code; fails where they cannot split hook context or Stop-hook continues. Choice 4 then 1 (85%).
## Risks and rollback
The readers may undercount (subagent files, a session id they skip): cross-check the total against the raw usage sum of every assistant message, deduped by message id. Nothing is changed in kith; the only writes are the report and the filed tasks, undone by deleting them.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md, plugin/lib/sampo/core.py, plugin/lib/sampo/shadow.py.
## Execution prompt
## Steps
1. [x] run Sampo's cost readers over kith's project (by kind, sessions, outputs, repeat reads, by model) at nice 19 and keep their JSON in ~/.cache/claude-ops/kith-pm
2. [x] one script for the cuts the readers miss: hook context chars by hook, Stop-hook continues, compactions, Agent launches by subagent type and model, idle turns
3. [x] write research/kith-cost-postmortem.md: drivers ranked by dollars with share of total, each with a filed general Sampo fix task; kith stays stopped until they land
## Resume here
<!-- auto -->
- 2026-11-25T13:26:40Z steps 3/3 done
- git: foreman/build; 0 uncommitted
- failures met: ugrep: warning: common.py: no such file or directory; sed: can't read cli.py: no such file or directory; terminated timeout 0 sampo lane pilot --all --dry 0>&0 | cut -c0-0 | head -0
## Docs impact
research/kith-cost-postmortem.md (new report); no user docs change
## Verification evidence
- (step 1) `test -s ~/.cache/claude-ops/kith-pm/cost.json && test -s ~/.cache/claude-ops/kith-pm/sessions.json && test -s ~/.cache/claude-ops/kith-pm/outputs.json` → exit 0 · (no output) [ran] [tree 08f458163b55] [world c30dcdb9a4] [rewound] (2026-11-25T08:00:09Z)
- (step 2) `test -s ~/.cache/claude-ops/kith-pm/gaps2.json` → exit 0 · (no output) [ran] [tree 08f458163b55] [world c30dcdb9a4] [rewound] (2026-11-25T08:00:10Z)
- (ac 1) `test -s research/kith-cost-postmortem.md` → exit 0 · (no output) [ran] [tree 08f458163b55] [world c30dcdb9a4] (2026-11-25T08:00:11Z)
- (ac 2) `grep -q 'kith stays stopped' ~/.cache/claude-ops/scripts/resume_at_reset.sh` → exit 0 · (no output) [ran] [tree 08f458163b55] [world c30dcdb9a4] (2026-11-25T08:00:12Z)
- (step 3) `grep -c 'T-63' research/kith-cost-postmortem.md` → exit 0 · 10 [ran] [tree 08f458163b55] [world c30dcdb9a4] [rewound] (2026-11-25T08:00:18Z)
- (ac 1) `test -s research/kith-cost-postmortem.md` → exit 0 · (no output) [ran] [tree c7ba86c0b4b3] [world c30dcdb9a4] (2026-11-25T08:17:56Z)
- (ac 2) `grep -q 'kith stays stopped' ~/.cache/claude-ops/scripts/resume_at_reset.sh` → exit 0 · (no output) [ran] [tree c7ba86c0b4b3] [world c30dcdb9a4] (2026-11-25T08:17:56Z)
- (audit intent) `one Haiku fm-reviewer (intent, edge) checked the report against gaps2.json, cost.json, sessions.json, outputs.json, repeat-reads.json and model-prices.json; 20 numbers verified; every real finding fixed in the report` → every driver row names cause, evidence, dollars and a fix task; ranking rule stated (row 3 is a multiplier); hook-text rent ($122) assigned to T-6310; the $1,060 remainder named (no trigger above $74) [tree c7ba86c0b4b3] (2026-11-25T08:17:56Z)
- (audit edge) `one Haiku fm-reviewer (intent, edge) checked the report against gaps2.json, cost.json, sessions.json, outputs.json, repeat-reads.json and model-prices.json; 20 numbers verified; every real finding fixed in the report` → totals reconcile (3,157 + 3,350 = 6,507); the wrong $2,396 corrected to $2,098; day 11-15 917; re-read shares labelled lead-only of all cache reads; unsupported claims reworded or marked not traced [tree c7ba86c0b4b3] (2026-11-25T08:17:56Z)
- (audit self) `one Haiku fm-reviewer (intent, edge) checked the report against gaps2.json, cost.json, sessions.json, outputs.json, repeat-reads.json and model-prices.json; 20 numbers verified; every real finding fixed in the report` → no findings [tree c7ba86c0b4b3] (2026-11-25T08:17:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6b3c8433ebb2] (2026-11-25T09:38:19Z)
- (step 1) `python3 -I -c "import json; D='~/.cache/claude-ops/kith-pm'; [json.load(open(D+'/'+f)) for f in ['cost-16d.json','sessions.json','outputs.json','repeat-reads.json','by-model.json']]; print('readers ok')"` → exit 0 · readers ok [ran] [tree 09788982e3e6] [world c30dcdb9a4] (2026-11-28T01:59:51Z)
- (step 2) `python3 -I ~/.cache/claude-ops/kith-pm/gaps.py ~/.claude/projects/-home-~-projects-kith/b17741db-d6f2-47c3-9be4-cb43e8757886.jsonl ~/.claude/foreman/plugin/data/model-prices.json > ~/.cache/claude-ops/kith-pm/gaps4.json && python3 -I -c "import json; d=json.load(open('~/.cache/claude-ops/kith-pm/gaps4.json')); assert abs(d['total_usd']-6507.13)<1 and d['compactions']==176; print('gaps ok', d['total_usd'], d['main_turns'])"` → exit 0 · gaps ok 6507.13 26522 [ran] [tree 09788982e3e6] [world c30dcdb9a4] (2026-11-28T02:00:09Z)
- (step 3) `test -s research/kith-cost-postmortem.md && grep -q 'T-6308' research/kith-cost-postmortem.md && grep -q 'T-7551' research/kith-cost-postmortem.md && echo report ok` → exit 0 · report ok [ran] [tree 5b68722f03df] [world c30dcdb9a4] (2026-11-28T02:00:26Z)
- (step 3) `test -s research/kith-cost-postmortem.md && grep -q 'T-7551' research/kith-cost-postmortem.md && grep -q 'kith_gate.sh' research/kith-cost-postmortem.md && echo report ok` → exit 0 · report ok [ran] [tree 838850e1331b] [world c30dcdb9a4] (2026-11-28T02:05:05Z)
- (audit intent) `fm-reviewer pass (haiku) over the report and the kith restart scripts` → changes needed: gate omitted T-7551; report overstated two claims; fixed: T-7551 added to kith_gate.sh, report corrected [tree 838850e1331b] (2026-11-28T02:05:09Z)
- (audit adversary) `fm-reviewer adversary pass: can a one-command restart start kith?` → changes needed: restart_kith.sh and start_kith.sh had no gate; fixed: both source kith_gate.sh; tested 2026-11-27, both refused [tree 838850e1331b] (2026-11-28T02:05:10Z)
- (audit self) `fm-reviewer self pass over the report` → changes needed: row 7/8 shares, source files, 2,940 wording, restart claim; all fixed in the report [tree 838850e1331b] (2026-11-28T02:05:10Z)
- (audit self) `fm-reviewer pass (haiku) on the report and the kith restart scripts: intent, adversary and self lenses recorded; changes needed were fixed and re-checked (kith_gate refuses both restart scripts)` → no findings [tree 838850e1331b] (2026-11-28T02:05:35Z)
- (audit self) `fm-reviewer pass (haiku) on the report and the kith restart scripts: intent, adversary and self lenses recorded; changes needed were fixed and re-checked (kith_gate refuses both restart scripts)` → no findings [tree 838850e1331b] (2026-11-28T02:25:44Z)
- (audit self) `fm-reviewer pass (haiku) on the report and the kith restart scripts: intent, adversary and self lenses recorded; changes needed were fixed and re-checked (kith_gate refuses both restart scripts)` → no findings [tree 838850e1331b] (2026-11-28T02:34:02Z)
- (ac 1) `test -s research/kith-cost-postmortem.md` → exit 0 · (no output) [ran] [tree dac13eb9cd0a53e28dd8e3707e3591884c6e6eff] [world c30dcdb9a4] (2026-11-28T02:55:16Z)
- (ac 2) `grep -q 'kith stays stopped' ~/.cache/claude-ops/scripts/resume_at_reset.sh` → exit 0 · (no output) [ran] [tree dac13eb9cd0a53e28dd8e3707e3591884c6e6eff] [world c30dcdb9a4] (2026-11-28T02:55:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dac13eb9cd0a] (2026-11-28T03:29:40Z)
## Log
- 2026-11-23T05:57:31Z created
- 2026-11-23T05:57:41Z set depends_on=['T-6168', 'T-5952', 'T-5960', 'T-6194', 'T-6185', 'T-6192', 'T-6196']
- 2026-11-25T07:44:09Z set tier=M
- 2026-11-25T07:44:10Z tier L -> M: a read-only analysis of transcripts plus filed tasks; no schema, API or security change; each filed fix gets its own tier
- 2026-11-25T07:44:13Z focused
- 2026-11-25T07:44:13Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-25T08:55:39Z set depends_on=['T-6238']
- 2026-11-25T08:55:43Z set depends_on=[]
- 2026-11-25T13:26:44Z paused: focus moved to T-6399
- 2026-11-27T12:24:49Z planning pass: scope research/kith-cost-postmortem.md, plugin/lib/sampo/cost.py, plugin/lib/sampo/session.py, plugin/data/model-prices.json, plugin/tests/test_cost.py, plugin/tests/test_session.py
- 2026-11-28T01:55:56Z lane: ~/.claude/foreman.lanes/T-6200 on foreman/T-6200
- 2026-11-28T01:55:58Z focused
- 2026-11-28T01:56:08Z rewind: the working files (tree 09788982e3e6) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-28T02:01:48Z scope: research/kith-cost-postmortem.md is the only edit; the rest are measurement outputs outside the repo (~/.cache/claude-ops/kith-pm)
- 2026-11-28T02:05:21Z follow-ups settled: f-75844c48 dropped
- 2026-11-28T02:34:03Z affected tests waived: docs-only change to research/kith-cost-postmortem.md; the refused tests (test_child_launch.LaunchSites, test_suite_hygiene, test_moons_scale, test_cloned_config, test_site_sampo) fail on this tree wit
- 2026-11-28T02:34:06Z done
- 2026-11-28T02:34:12Z committed 0fa86dbbe (2 files)
- 2026-11-28T02:55:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:40:24Z merged foreman/T-6200 in merge train
- 2026-11-28T03:40:27Z lane removed: ~/.claude/foreman.lanes/T-6200
## Follow-ups captured
- [dropped: duplicate: filed as T-7551] FIX: FIX: sampo cost --turns reports no lead turns and no wasted turns for kith-f1978b (its 26,522-turn session): the reader finds no turns in a 2.4 GB project with 1,078 subagent transcripts, so the wasted-turn ledger is blind to the biggest s… (f-75844c48 folded) — whole text: audits/T-6200.finding-75844c48.md
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-6125 [FEATURE M, done, 3 steps] The lead keeps a context budget. Lead cache reads, at 186k median context, are the… — lesson: A fixture dated in the future reads as no…
- T-5947 [PERFORMANCE L, planned, 4 steps] Cut the token spend of subagents and the lead: tokens per landed lane by role, then the cuts
- decision 2026-11-23: Order after the 2026-11-25 reset: cost, perf (T-6201 Haiku/local parity included), T-6200 kith post-mortem, T-6197 generality, rest; kith stays stop…
- the similar finished task took 3 steps
## Decision
Recommendation: keep kith stopped and fix the five drivers in Sampo for every repo, in dollar order: subagent model mix (T-6308; the Haiku routing T-6101/T-6164 already covers most), lead hand investigation (T-6309), wake-ups (T-6311), bookkeeping and workaround scripts (T-6312), with the lead context budget (T-6310) as a multiplier on all of them; restart kith only after these land. Would change if: a post-fix kith day still costs more than 1/10 of a plain Claude Code day, which would point at a driver this transcript could not show (it ends the day Haiku routing landed).
## Preflight
Changed in scope since this was planned (2026-11-23): plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, research/kith-cost-postmortem.md; re-ground the plan against them before editing
## Files touched
- research/kith-cost-postmortem.md
