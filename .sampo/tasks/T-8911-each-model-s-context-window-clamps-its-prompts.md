---
id: T-8911
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:28:38Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
builder: 2026-12-03T06:28:38Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Each model's context window clamps its prompts
## Raw request
> FEATURE: Each model's context window clamps its prompts
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: models.py:300 ctx_variant and doctor.py:775 handle num_ctx for local models only. A table of each model's window trims briefs and cards by priority before a call, so a smaller model never gets a cut-off prompt. @plugin/lib/sampo/models.py
> DONE-WHEN: a brief longer than a model's window is trimmed by priority to fit and keeps its criteria :: python3 plugin/tests/run.py test_models -k context_clamp
## Interpretation
Reading 1 (chosen): models.complete() clamps the messages it sends to a local (loopback) profile's declared or served context window, less an output reserve, trimming a brief or card by section priority (log, follow-ups, docs, evidence, non-goals, risks first; acceptance criteria, steps and the request last) so the criteria always survive. Reading 2 (ruled out): a window table for hosted models (Claude, GPT) too, because a profile without a declared context defaults to 8192 (models.py:275), so clamping hosted profiles would wrongly cut 200k-window models; smith.fit (smith.py:1666) already trims by priority for its own agent loop, but cards (callcards._ask) and every other models.complete caller get no clamp.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a brief longer than the window is trimmed by section priority to fit and still holds its acceptance criteria and the request — verify with `python3 plugin/tests/run.py test_models -k context_clamp`
- [ ] a hosted (non-loopback) profile and a prompt already inside the window are sent unchanged — verify with `python3 plugin/tests/run.py test_models -k context_clamp_unchanged`
## Non-goals
## Approach (options → choice → why)
Option 1: a pure models.clamp(profile, messages, max_tokens) that drops low-priority '## ' sections, then middle-truncates the longest non-system message, called at the top of complete() for loopback openai profiles; likely outcome: every card, brief and ahead/steer call is covered once, smith.fit stays as the earlier trim. Option 2: use-what-exists: extend smith.fit to all callers; likely outcome: it needs a run object and is tied to the agent loop, so cards cannot call it. Option 3: do-less: clamp only in callcards._ask; fails if: other complete() callers (ahead, steermeter, playbooks) still send cut-off prompts. Option 4: clamp every profile by its context; fails if: a hosted profile with no declared context (default 8192) gets its prompts cut to 8k. Choice 1 (75%): one choke point, loopback only where the context is probed and real.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_models.py class ContextClamp: a 40k-char brief with Log, Docs impact, Acceptance criteria sections sent through m.complete to a Fake loopback profile of context 4096 must arrive under the room with the criteria intact (red: it arrives whole); also an in-window prompt and a non-loopback profile arrive unchanged  <- CURRENT
2. [ ] Add models.clamp(profile, messages, max_tokens) in plugin/lib/sampo/models.py: room = (served or context) minus min(max_tokens, ctx//4), chars/4 as smith._tokens; cut sections by a SECTION_PRIORITY table lowest first, then middle-truncate the longest non-system message with a cut-note; never touch the system message or the final user line
3. [ ] Call clamp at the top of complete() after refuse_here for openai-kind profiles whose base_url host is_loopback; run test_models, test_callcards and test_smith for regressions, then python3 plugin/tests/run.py test_models -k context_clamp
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_models -k context_clamp` → ✗ exit 1 · run.py: no test matches test_models with -k context_clamp [ran] [world c30dcdb9a4] (2026-12-03T06:28:13Z)
- (ac 2) `python3 plugin/tests/run.py test_models -k context_clamp_unchanged` → ✗ exit 1 · run.py: no test matches test_models with -k context_clamp_unchanged [ran] [world c30dcdb9a4] (2026-12-03T06:28:13Z)
## Log
- 2026-11-30T16:44:22Z created
- 2026-12-03T06:28:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8911.builder.md
## Follow-ups captured
