---
id: T-1382
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: [T-1390]
source: user
created: 2026-10-21T16:51:02Z
updated: 2026-11-16T21:00:28Z
base: 525e41615d5afa9b5d0efd027630da2fffa07f36
base_tree: 4f89064e388d8a21d2ac4260c48abb596e6bb689
plan0_at: 2026-10-21T16:51:44Z
plan0_scope: []
builder_model: sonnet
builder_returned: 2026-11-08T18:37:49Z
verified: ok
unproven: [data, meaning, research-uncited, typed]
---
# Super recursive brainstorm of fm and fm code, integrating anthropics' six public repos: every idea grounded and scored, the slate built in rounds, re-brainstormed until dry
## Raw request
> Super recursive wild brainstorm on fm and fm code, integrating anthropics' six public repos automatically (verbatim: 'and integrate all of these too, automatically, super enhanced harness, etc. fully featured/implemented, super recursive wild brainstorm on fm and fm code' — skills, claude-code, claude-cookbooks, claude-plugins-official, financial-services, prompt-eng-interactive-tutorial)
## Interpretation
The user wants fm code 10x better and fully featured, working with any CLI or model, with full management, and the six anthropics repos (skills, claude-code, claude-cookbooks, claude-plugins-official, financial-services, prompt-eng-interactive-tutorial) integrated automatically into fm and fm code. Super mode: recursive rounds past every earlier idea until a round comes back dry.
## Assumptions (confidence)
## Acceptance criteria
- [x] research/brainstorm-fm-anthropic-catalogue.md places every idea of the round in a cluster with grounding, score and mark — verify with `test -s state/projects/foreman-4a056f/research/brainstorm-fm-anthropic-catalogue.md`
- [x] every build mark is a brief (planned or in the inbox with its plan line) and the catalogue is a checklist page — verify with `fm queue`
## Non-goals
## Approach (options → choice → why)
Inputs: research/claude-code-capabilities.md (recon of the claude-code repo) and a recon of the other five repos; the round-1 catalogue (brainstorm-fm-code-catalogue.md) and its ideas.md as --seen. fm mission composes the pack; fm ideas --rounds 4 --deepen 3 --seen <earlier ideas.md>; ground every cluster (recon agents per area); score and mark; brief every build mark; a checklist page; build in rounds with builders; re-brainstorm past every ideas.md until dry. Alternatives: build the open slate only (misses the repos and Claude Code parity), or one lens pass (not what 'super recursive wild' asks).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Pack: fm mission plus both repo recons, the round-1 catalogue, fm code's state; fm ideas --rounds 4 --deepen 3 --seen
2. [x] Merge, cluster and ground every cluster; score and mark; record the catalogue
3. [x] Brief the build marks; checklist page; start the build rounds
4. [x] After each build round, a cheap probe (two lenses, --rounds 2, --seen all) until dry
5. [x] Dry probe round 3 with the six-repo recon in the pack (T-1390 done): two lenses, --rounds 2, a local model, past every earlier ideas.md; under 3 grounded ideas of value → decide dry and close; else ground, brief and build
## Resume here
<!-- auto -->
- 2026-10-21T17:03:05Z step 1/4: Pack: fm mission plus both repo recons, the round-1 catalogue, fm code's state; fm ideas --rounds 4 --deepen 3 --seen
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/af0c3568-df7b-4d21-90d3-c48d315ddcfa/scratchpad/pack2-addendum.md
## Docs impact
none: research only; the catalogue's Round 3 table is the record
## Verification evidence
- (step 1) `test -s state/projects/foreman-4a056f/research/brainstorm-fm-anthropic-catalogue.md && fm inbox | grep -cE 'T-1(38[89]|39[0-9]|40[0-9]|41[0-2])'` → exit 0 · 25 [ran] [tree 1ed2d58e676b] (2026-10-21T17:32:05Z)
- (step 2) `test -s state/projects/foreman-4a056f/research/brainstorm-fm-anthropic-catalogue.md && fm inbox | grep -cE 'T-1(38[89]|39[0-9]|40[0-9]|41[0-2])'` → exit 0 · 25 [ran] [tree 1ed2d58e676b] (2026-10-21T17:32:06Z)
- (step 3) `test -s state/projects/foreman-4a056f/research/brainstorm-fm-anthropic-catalogue.md && fm inbox | grep -cE 'T-1(38[89]|39[0-9]|40[0-9]|41[0-2])'` → exit 0 · 25 [ran] [tree 1ed2d58e676b] (2026-10-21T17:32:08Z)
- (step 4) `test -s state/projects/foreman-4a056f/research/brainstorm-fm-anthropic-probe1.md || sampo research show brainstorm-fm-anthropic-probe1` → exit 0 · ## Next probe / Put the open Agent Skills brief (T-1390) and the two repo recons in the pack, use lenses "reliability" and "simplicity", and `--seen-latest 20`. Do it after T-1390 lands: that is the n [ran] [tree 4f89064e388d] [world 3c28630d6b] (2026-11-08T18:37:33Z)
- (step 5) `sampo ideas --pack t1382-pack.md --lens 'capability map' --lens approaches --rounds 2 --model local --seen (round 1, probe 1)` → 42 new distinct titles (r2 approaches failed its format); grounded in the catalogue's Round 3 table: 0 new of value; dry [tree d283a79f2776] (2026-11-16T20:59:18Z)
- (ac 1) `test -s state/projects/foreman-4a056f/research/brainstorm-fm-anthropic-catalogue.md` → exit 0 · (no output) [ran] [tree d283a79f2776] [world c30dcdb9a4] (2026-11-16T20:59:57Z)
- (ac 2) `fm queue` → exit 0 · ↳ after T-4185: named in its request / Dangling: T-3249→T-3265, T-3312→T-3265, T-3362→T-3339 [ran] [tree d283a79f2776] [world c30dcdb9a4] (2026-11-16T20:59:57Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree d283a79f2776] [world c30dcdb9a4] (2026-11-16T20:59:57Z)
- (audit intent) `self: grounded all 42 titles of the round-3 probe against the catalogue's slate S1-S25, MASTER.md and plugin/lib (greps for ls-remote, check_upstream, pr.py threads, sampo bus, otel, managed settings, vim mode; canary def cmd_capture found); spot-checked two 'built' verdicts by reading pr.py:1 (T-1087 review comments to steps) and doctor.py:1643 check_upstream` → the step asked for a cheap probe past every earlier ideas.md and a dry call under about three grounded ideas of value; 0 survived, each title placed in a cluster with its mark, none dropped silently [tree d283a79f2776] (2026-11-16T20:59:57Z)
- (audit edge) `self: grounded all 42 titles of the round-3 probe against the catalogue's slate S1-S25, MASTER.md and plugin/lib (greps for ls-remote, check_upstream, pr.py threads, sampo bus, otel, managed settings, vim mode; canary def cmd_capture found); spot-checked two 'built' verdicts by reading pr.py:1 (T-1087 review comments to steps) and doctor.py:1643 check_upstream` → round 2's approaches lens failed its format, so the probe had three of four lens-rounds; the two capability-map rounds ran on the same pack, so the dry call does not rest on the missing lens [tree d283a79f2776] (2026-11-16T20:59:57Z)
- (audit adversary) `self: grounded all 42 titles of the round-3 probe against the catalogue's slate S1-S25, MASTER.md and plugin/lib (greps for ls-remote, check_upstream, pr.py threads, sampo bus, otel, managed settings, vim mode; canary def cmd_capture found); spot-checked two 'built' verdicts by reading pr.py:1 (T-1087 review comments to steps) and doctor.py:1643 check_upstream` → tried to break the dry call: a local model on a 4873-word pack could miss what Claude would find, but rounds 1-2 ran on Claude over 10 lenses and 520 ideas, and this probe's titles all mapped to that slate; no code ran or changed, so the security-sensitive names come from trunk files, not this task [tree d283a79f2776] (2026-11-16T20:59:57Z)
## Log
- 2026-10-21T16:51:02Z created
- 2026-10-21T16:51:37Z planned from capture
- 2026-10-21T16:51:43Z focused
- 2026-10-21T16:52:27Z paused: focus moved to T-1336
- 2026-10-21T17:02:33Z re-based: what other work changed while it was paused isn't its own change
- 2026-10-21T17:02:33Z focused
- 2026-10-21T17:03:06Z paused: focus moved to T-1343
- 2026-10-21T17:32:10Z blocked: step 4 (re-brainstorm past every ideas.md until dry) runs after this build round lands (T-1388..T-1412)
- 2026-11-06T03:53:41Z unblocked
- 2026-11-08T18:33:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-1382.builder.md
- 2026-11-08T18:34:09Z focused
- 2026-11-08T18:38:09Z probe1 (builder, 2026-11-08): 41 new ideas but off-topic (the generic mission pack had no recon of the six repos, so they drifted to the morning card, multi-machine and trust); not a valid dry test. Next probe after T-1390 lands, with the repos' recon in the pack, reliability and simplicity lenses, --seen-latest 20 (research brainstorm-fm-anthropic-probe1)
- 2026-11-08T18:38:09Z set depends_on=['T-1390']
- 2026-11-08T18:38:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae094e1cf79d019f8; dropped: no change to land: the probe needs T-1390 first; the task waits on it
- 2026-11-16T20:59:09Z focused
- 2026-11-16T20:59:29Z scope: the only file written is the research catalogue under state (sampo research add --append); no code changed
- 2026-11-16T21:00:28Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1381 [RESEARCH M, dropped, 3 steps] Capability map: what Claude Code does (from its public GitHub repo) against fm code today, every gap grounded and scored, the slate…
- T-1331 [RESEARCH M, blocked, 6 steps] Super recursive brainstorm of fm code: every idea grounded and scored, the slate built in rounds, re-brainstormed until dry
- T-1029 [RESEARCH L, done, 5 steps] Super recursive brainstorm: anything on the table to make Foreman super good; build, revie — lesson: Show the whole catalogue, not a s…
- decision 2026-10-16: Foreman Code (T-1207) is built as fm code: Foreman's own loop where the harness runs the stations and models fill small JSON slots, over one stdlib …
## Decision
Round 3's dry probe (a local model, two lenses, two rounds, past every earlier ideas.md) gave 42 new titles; grounding put every one in a cluster: built (upstream watch, claude-compatible flags, hooks and Ward, lanes, sampo bus, pr threads, sampo cost), folded into T-3856 (long context), or skipped with a reason (org controls, MCP stack, TUI modes, telemetry, cookbook ports). No new idea of value survived, under the bar of about three, so the recursive rounds end here. The table is in research/brainstorm-fm-anthropic-catalogue.md.
## Lessons
- A dry probe's 42 titles were reformulations of round 1's slate (CHANGELOG watch, compatible flags, hooks, worktrees): a --seen list deduplicates titles, not capabilities, so a cluster-level grounding against the slate settles a probe faster than per-title greps
## Files touched
- .fm-scratch/probe1.md
- research/gap.jsonl
- research/models/frozen.json
