---
id: T-5502
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-11-30T06:55:23Z
base_note: Calibration: this plan states Choice 55% where FEATURE M closes (765) held on the first finish 96% of the time: 41 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
batched_in: T-7027
rival_at: 2026-11-27T00:35:26Z
rival_split: true
---
# New agent types where a job is frequent, narrow and cheaper on a smaller model, each…
## Raw request
> FEATURE: new agent types where a job is frequent, narrow and cheaper on a smaller model, each kept only when it beats what it replaces on tokens per accepted result: a planner (brief drafts), a closer (CHANGELOG, audits, close prep on Haiku), a conflict resolver for lanes parked on a conflict, and per-lens reviewers (edge and adversary on Sonnet, maintainer and docs on Haiku)
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): first the closer (CHANGELOG, audit and close prep on Haiku) and the per-lens reviewer split (edge and adversary on Sonnet, maintainer and docs on Haiku), because the lens templates already exist (cli.py:8340 _LENS_TPL in references/audit.md) and cmd_audit already prints one brief per lens. Reading 2 (ruled out): the planner and the conflict resolver first, because they have no existing split to measure against.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo audit prep prints, for each lens, an agent type and model (edge, adversary sonnet; maintainer, docs haiku) — verify with `python3 plugin/tests/run.py test_audit -k lens_agent_and_model`
- [ ] A keep-or-drop report compares tokens per accepted result for each new type with the old fm-reviewer and prints 'drop' when it is not cheaper — verify with `python3 plugin/tests/run.py test_audit -k agent_type_keep_or_drop`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add plugin/agents/closer.md (model haiku) and give cmd_audit a per-lens agent type and model next to each lens brief. Likely outcome: cheaper review for the lenses that need no reasoning. Keep it only if tokens per accepted result beats the current single reviewer; sampo lane stats and audits already record outcomes.
2) do less: only per-lens model hints in the audit output, with no new agent files. Fails if: the user wants the types themselves.
3) Add all four types at once. Fails if: nothing can be measured per type and a worse one stays.
4) Closer only. Fails if: the review split, the bigger saving (reviewers run 190 times against 158 builds), waits.
Choice 1 (55%): lens templates exist, and a per-lens model is a change to the audit output, not a new subsystem.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: write lens_agent_and_model and agent_type_keep_or_drop in test_audit.py. WAITS on the rename for the agent names (sampo:reviewer, sampo:closer).  <- CURRENT
2. [ ] Add the agent files and a lens-to-agent table in cli.py near _LENS_TPL.
3. [ ] Add the keep-or-drop report beside sampo lane stats, reading the SubagentStop usage already recorded (hooks.py:2330).
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:18:11Z set tier=M
- 2026-11-22T01:18:17Z planned: it has criteria and steps
- 2026-11-22T01:18:19Z plan: files it changes: plugin/agents/closer.md, plugin/agents/reviewer.md, plugin/lib/sampo/cli.py, plugin/skills/intake/references/audit.md, plugin/tests/test_audit.py
- 2026-11-26T01:49:32Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:18Z batched into T-7027
- 2026-11-30T06:55:23Z data: each main-thread call re-reads 62k of system prompt and tool schemas, each subagent call starts at 55k (44,395 calls, 2,437.7M); a minimal schema per role is the biggest fixed-prefix cut (brainstorm T-8623)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Build new `plugin/agents/sampo-*.md` subagents (`planner`, `closer`, `conflict-resolver`, `reviewer-edge`, `reviewer-adversary`, `reviewer-maintainer`, `reviewer-docs`) and route `plugin/lib/sampo/core.py` to them for narrow jobs instead of `general-purpose` or overbroad `builder`.
- Make each new agent persist only when `tokens_per_accepted_result` measured in `plugin/lib/sampo/train.py` or an accept harness beats the replaced agent, using accepted-result events aligned with `plugin/tests/test_accept_check.py`.
- Treat the request as a naming cleanup: expose `sampo:builder` and specialist names through `plugin/bin/sampo` / `plugin/lib/fmcli.py`, deprecate `sampo:fm-builder` and `general-purpose`, and preserve replay compatibility.
- Treat it as lane-state routing: planner for brief drafts, closer for CHANGELOG/audit/close prep, conflict resolver when a lane is parked on conflict in `plugin/lib/fmcore.py`, and per-lens reviewers selected from task metadata in `plugin/lib/fmhooks.py`.
Approaches:
- Add frontmatter agent profiles under `plugin/agents/` with pinned models: Haiku for `planner`, `closer`, `reviewer-maintainer`, `reviewer-docs`; Sonnet for `reviewer-edge`, `reviewer-adversary`, and likely `conflict-resolver`, each with narrow tool permissions.
- Add an explicit dispatch table in `plugin/lib/sampo/core.py` keyed by task shape and lane state: brief draft → `planner`, close/audit → `closer`, `lane.parked_on == "conflict"` → `conflict-resolver`, review lens → matching reviewer.
- Add a cost gate in `plugin/lib/sampo/train.py` computing rolling `tokens_per_accepted_result` per agent and demoting any new agent that does not beat its replaced baseline, with benchmark coverage in `plugin/tests/test_accept_harness.py`.
- Rename and alias agent identities in `plugin/bin/sampo`, `plugin/lib/fmcli.py`, and `plugin/agents/` frontmatter so `sampo:builder` replaces `sampo:fm-builder` and `general-purpose` maps to the cheapest specialist, verified by `python3 plugin/tests/e2e/roundtrip.py`.
Failure modes:
- New `plugin/agents/` prompts inherit builder behavior—broad tools, full test reruns, no effective model pinning—so dispatching through `sampo/core.py` lowers no tokens and does not reduce latency.
- `fmhooks.py` or `sampo/core.py` triggers `conflict-resolver` before the lane is actually parked on conflict in `fmcore.py`, or runs `reviewer-edge` / `reviewer-adversary` on every edit, increasing agent count and hand-offs.
- `tokens_per_accepted_result` in `train.py` counts run tokens, cache reads, or unaccepted sessions instead of accepted results, making a Haiku agent look cheaper than Opus-backed `general-purpose` because the denominator changes.
- Removing `fm` from agent names breaks `fmhooks.py`, `fmcli.py`, `.sampo/tasks` replay data, and fixtures still calling `sampo:fm-builder` or `general-purpose`, causing `python3 plugin/tests/e2e/roundtrip.py` and `fm replay` failures.
## Dissent
- [x] rival reading: Build new `plugin/agents/sampo-*.md` subagents (`planner`, `closer`, `conflict-resolver`, `reviewer-edge`, `reviewer-adversary`, `reviewer-maintainer`, `reviewer-docs`) and route `plugin/lib/sampo/core.py` to them for narrow jobs instead of `general-purpose` or overbroad `builder`. — answered: adopted in part: planner first (it takes brief and plan drafting off the lead, the main cost), then closer and conflict-resolver; the reviewer lenses already exist as fm-reviewer lenses
- [x] rival reading: Make each new agent persist only when `tokens_per_accepted_result` measured in `plugin/lib/sampo/train.py` or an accept harness beats the replaced agent, using accepted-result events aligned with `plugin/tests/test_accept_check.py`. — answered: adopted: an agent stays only when tokens per accepted result beat what it replaced (measured, not assumed)
- [x] rival reading: Treat the request as a naming cleanup: expose `sampo:builder` and specialist names through `plugin/bin/sampo` / `plugin/lib/fmcli.py`, deprecate `sampo:fm-builder` and `general-purpose`, and preserve replay compatibility. — answered: rejected: renames are churn with no cost or speed win
- [x] rival reading: Treat it as lane-state routing: planner for brief drafts, closer for CHANGELOG/audit/close prep, conflict resolver when a lane is parked on conflict in `plugin/lib/fmcore.py`, and per-lens reviewers selected from task metadata in `plugin/lib/fmhooks.py`. — answered: adopted: dispatch by lane state (unplanned -> planner, close prep -> closer, conflict park -> resolver)
- [x] rival approach: Add an explicit dispatch table in `plugin/lib/sampo/core.py` keyed by task shape and lane state: brief draft → `planner`, close/audit → `closer`, `lane.parked_on == "conflict"` → `conflict-resolver`, review lens → matching reviewer. — answered: adopted: one dispatch table keyed by task shape and lane state, in the lanes/pilot code that already picks roles
- [x] rival approach: Add a cost gate in `plugin/lib/sampo/train.py` computing rolling `tokens_per_accepted_result` per agent and demoting any new agent that does not beat its replaced baseline, with benchmark coverage in `plugin/tests/test_accept_harness.py`. — answered: adopted: the cost gate is reading 2's measurement, reusing sampo cost per-role rows
- [x] rival approach: Rename and alias agent identities in `plugin/bin/sampo`, `plugin/lib/fmcli.py`, and `plugin/agents/` frontmatter so `sampo:builder` replaces `sampo:fm-builder` and `general-purpose` maps to the cheapest specialist, verified by `python3 plugin/tests/e2e/roundtrip.py`. — answered: rejected: same as 3, renames are churn
