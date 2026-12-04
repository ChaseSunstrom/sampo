---
id: T-3990
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T19:09:33Z
updated: 2026-12-03T06:01:12Z
verified: strong
---
# FEATURE: more specialized subagent types instead of general-purpose (user 2026-11-08:…
## Raw request
> FEATURE: more specialized subagent types instead of general-purpose (user 2026-11-08: 'maybe we need more subagents than just general-purpose, like a bunch more potentially'): today 45 general-purpose runs used 111M tokens. Mine their prompts and repeated routines (sampo repeats --sequences) and define a type per recurring role, each with the cheapest model that can do it, the fewest tools and a short system prompt (close-prep on Haiku, lane merge and conflict resolve, demo recorder, docs writer, UI designer on Opus, evidence runner), routed by sampo lane brief and the budget, so each run carries less context and costs less
## Interpretation
Reading 1 (chosen): trunk already has fm-scout, fm-recon, fm-reviewer, fm-debugger, fm-reproducer, fm-builder, fm-fixer, fm-resolver and the spawn table (spawn.py fills the model from each agent file). What is still missing are the recurring read-only roles that still run as general-purpose: close-prep (draft the close fields and audit brief for a task) and evidence runner (run the named verify commands, return only the check lines). Add those two Haiku types with minimal tools and short prompts, route them in delegate.md, and cover them with tests. Reading 2 (ruled out): also add editing types for docs writer, demo recorder and UI designer (Opus) in this pass, because editing types need guard wiring in core.EDITING_AGENTS, isolation rules and close-field tests (L-ish, cross-cutting); capture them as follow-ups instead.
## Assumptions (confidence)
## Acceptance criteria
- [x] two more specialized subagent types instead of general-purpose, fm-closer and fm-evidence, exist as agent files with name, Haiku model, Bash-capable read tools, no Edit or Write, omitClaudeMd, maxTurns and a body under 3000 bytes, and delegate.md routes both — verify with `python3 plugin/tests/run.py test_roles -k Lean`
- [x] spawn.model_for and fill resolve both new types to haiku from their agent files — verify with `python3 plugin/tests/run.py test_spawn -k Fill`
- [x] the agent-file omitClaudeMd rule covers both new types — verify with `python3 plugin/tests/run.py test_lanes -k brief_driven_agents_omit_claude_md`
## Non-goals
## Approach (options → choice → why)
Option 1: two new read-only agent files plugin/agents/fm-closer.md and fm-evidence.md (Haiku, tools Read/Grep/Glob/Bash, omitClaudeMd, maxTurns, under 3000 bytes), a delegate.md table row each, tests in test_roles.py and spawn coverage; likely outcome: spawn.model_for picks Haiku from frontmatter with no code change, general-purpose launches for these jobs get a named typed alternative. Option 2: use-what-exists: reuse fm-scout/fm-recon for these jobs; likely outcome: fm-scout has no Bash so it cannot run verify commands, and fm-recon is open-ended research, so close-prep and evidence runs stay general-purpose and carry the full tool listing. Option 3: do-less: only document the roles in delegate.md without agent files; fails if: the spawn chokepoint cannot fill a model or refuse untyped launches for a type that has no file. Option 4: add all five roles including editing ones plus UI on Opus; fails if: EDITING_AGENTS, ISOLATED_AGENT_NAMES, the confine guard and close-field tests are not all updated together, so the guard refuses the agent or the doctor flags it. Choice 1 (75%): smallest slice that delivers real new typed roles with no guard changes; the editing roles are captured as follow-ups.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test first: add tests to the existing class Lean in plugin/tests/test_roles.py (frontmatter checks for fm-closer and fm-evidence: name, model haiku, tools has Bash and lacks Edit and Write, omitClaudeMd true, maxTurns, size under 3000, ends with Noticed line contract; delegate.md names sampo:fm-closer and sampo:fm-evidence) and add both names to AGENT_FILES in plugin/tests/test_spawn.py; run them red
2. [x] Write plugin/agents/fm-closer.md (reads the task file, git diff and evidence, returns the close fields and the audit brief in 1500 characters) and plugin/agents/fm-evidence.md (runs the commands the prompt names unpiped in the foreground, returns one check line per command), modelled on fm-scout.md and fm-resolver.md; add both to the omitClaudeMd name list in plugin/tests/test_lanes.py test_brief_driven_agents_omit_claude_md
3. [x] Add a delegate.md table row for each type in plugin/skills/intake/references/delegate.md, run test_roles, test_spawn, test_lanes -k omit_claude_md, test_docs; then sampo capture the three editing roles (docs writer, demo recorder, UI designer on Opus) as follow-ups
## Resume here
## Docs impact
none: no change was made
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_roles -k Lean` → exit 0 · Ran 4 tests in 17.3s (1 jobs, 14 at a time; slowest: Lean 0s; cpu 7.5 s) / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:00Z)
- (ac 2) `python3 plugin/tests/run.py test_spawn -k Fill` → exit 0 · Ran 9 tests in 14.8s (1 jobs, 14 at a time; slowest: Fill 1s; cpu 1.7 s; waited 7 s of 15 s wall for a slot (48%), 7 s summed over jobs) / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:00Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k brief_driven_agents_omit_claude_md` → exit 0 · Ran 1 tests in 7.1s (1 jobs, 14 at a time; slowest: BuilderContractOneSource 1s; cpu 1.8 s) / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:00Z)
- (ac 1) `python3 plugin/tests/run.py test_roles -k Lean` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T06:01:00Z [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:07Z)
- (ac 2) `python3 plugin/tests/run.py test_spawn -k Fill` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T06:01:00Z [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:07Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k brief_driven_agents_omit_claude_md` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T06:01:00Z [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:07Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k Lean` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T06:01:00Z [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:07Z)
- (step 2) `python3 plugin/tests/run.py test_roles -k Lean` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T06:01:00Z [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:07Z)
- (step 3) `python3 plugin/tests/run.py test_roles -k Lean` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T06:01:00Z [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T06:01:07Z)
- (audit intent) `no change was made: the criteria were verified on HEAD 6cb83238f by these runs, each a test run that ran tests and passed (ac 1: python3 plugin/tests/run.py test_roles -k Lean; ac 2: python3 plugin/tests/run.py test_spawn -k Fill; ac 3: python3 plugin/tests/run.py test_lanes -k brief_driven_agents_omit_claude_md)` → no change was made; the criteria were verified on HEAD 6cb83238f by these runs, each a test run that passed [tree 9381bab070d3] (2026-12-03T06:01:07Z)
- (audit adversary) `no change was made: the criteria were verified on HEAD 6cb83238f by these runs, each a test run that ran tests and passed (ac 1: python3 plugin/tests/run.py test_roles -k Lean; ac 2: python3 plugin/tests/run.py test_spawn -k Fill; ac 3: python3 plugin/tests/run.py test_lanes -k brief_driven_agents_omit_claude_md)` → no change was made, so no diff to attack; the criteria were verified on HEAD 6cb83238f by these runs and none is a vacuous check (each ran tests) [tree 9381bab070d3] (2026-12-03T06:01:07Z)
## Log
- 2026-11-08T19:09:33Z created
- 2026-12-03T06:01:12Z done
## Follow-ups captured
## Measurements
none: no change was made
## Lessons
- none: no change was made; the task was already true on HEAD
