---
id: T-8919
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:37:24Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# An observer writes a short session summary at Stop
## Raw request
> FEATURE: An observer writes a short session summary at Stop
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: claude-mem's observer. Only fmfriction and the SessionStart recap exist. At session end, a cheap model writes what was done, decided and left open into the task story, so the next session starts from it.
> DONE-WHEN: a session that edits and stops leaves one summary in the active task's story :: python3 plugin/tests/run.py test_hooks -k session_summary
## Interpretation
Reading 1 (chosen): at Stop, when this session edited files under the active task, a detached cheap-model (Haiku) pass writes one short 'session summary: done / decided / open' line into that task's Log (the story, read by recall.render_story and the Resume here recap), once per session and task. Reading 2 (ruled out): summarise inside the Stop hook itself or write a new store like claude-mem's database, because the hook has a 30 s budget and may never call a model (steermeter.spawn_detached rule), and the task Log already feeds the next session.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a Stop after a session edited files under the active task spawns one summary pass, and summarize() leaves exactly one 'session summary' line in that task's Log (a second Stop for the same session adds none; no edits or a sensitive project adds none) — verify with `python3 plugin/tests/run.py test_hooks -k session_summary`
## Non-goals
## Approach (options → choice → why)
Option 1: new module plugin/lib/sampo/sessum.py with summarize(p, sid, ask=None) (gather this session's touched files from the ledger plus the last assistant message, one Haiku call via ideas.run_child, append_log one line), spawned detached from hooks._stop like steermeter.spawn_detached; likely outcome: matches the existing pattern, testable with an injected ask. Option 2: use-what-exists: extend core.checkpoint's Resume here auto lines with a model summary; likely outcome: checkpoints are not at Stop and the auto block is overwritten each time, so the summary is lost. Option 3: do-less: log a facts-only line (files touched, step) with no model; fails if: the request wants what was decided and left open, which needs a model to read the reply. Option 4: summarise synchronously in the Stop hook; fails if: the model call exceeds the 30 s hook timeout and blocks every Stop. Choice 1 (80%): the detached pass keeps Stop fast, reuses run_child, and the Log is where the next session already reads.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_hooks.py (class SessionSummary, method names with session_summary): summarize with a stub ask appends one line to the active brief Log; a repeat for the same session adds none; no touched events or a sensitive project writes none; the Stop hook with edits calls the spawn once  <- CURRENT
2. [ ] Add plugin/lib/sampo/sessum.py: summarize(p, sid, ask=None) reading the ledger touched events for this session and task, one Haiku call (ideas.run_child, short strict prompt, text clipped to 300 chars), append_log, a per-session stamp for once-only; spawn_detached(p, sid, msg) modelled on steermeter.spawn_detached (honours FOREMAN_NO_BACKGROUND), and a hidden 'sessum --tick' CLI entry registered like 'steers --tick'
3. [ ] Call sessum.spawn_detached from hooks._stop beside the steermeter spawn, in try/except with log_error, skipping oneoff and headless runs; run the test, then sampo check --affected and update docs for the new verb if test_docs asks
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k session_summary` → ✗ exit 1 · run.py: no test matches test_hooks with -k session_summary [ran] [world c30dcdb9a4] (2026-12-03T06:37:24Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
