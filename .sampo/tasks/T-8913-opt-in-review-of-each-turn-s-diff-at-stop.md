---
id: T-8913
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:36:44Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
builder: 2026-12-03T06:36:44Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Opt-in review of each turn's diff at Stop
## Raw request
> FEATURE: Opt-in review of each turn's diff at Stop
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: security-guidance's Stop-hook diff review. The Stop gate checks evidence only (MASTER.md:402) and sampo:review runs per close. An opt-in, cheap-model review of the turn's diff at Stop, findings as a capture, never a block on the first pass. @plugin/lib/sampo/hooks.py
> DONE-WHEN: with the switch on, a Stop after an edit runs one review of that turn's diff and files its findings; off, nothing runs :: python3 plugin/tests/run.py test_hooks -k turn_review
## Interpretation
Reading 1 (chosen): an opt-in project switch (meta key turn_review, default off) makes the Stop hook spawn, detached and throttled like steermeter.spawn_detached, one cheap-model review of the working-tree diff changed since the last reviewed diff; its findings are filed as one capture (eco.capture_once, source turn_review, so the triggers budget bounds it); it never returns a block. Off: nothing is spawned, no stamp written. Reading 2 (ruled out): block the Stop on findings or run the five-lens sampo:review per turn, because the request says never a block on the first pass and cheap, and a per-turn five-lens review costs far more than it finds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with the switch on, a Stop after an edit marks one review of that turn's diff (once per distinct diff), and off writes nothing — verify with `python3 plugin/tests/run.py test_hooks -k turn_review`
- [ ] the review tick sends the diff to the model once and files its findings as a single capture, files nothing for a clean answer or an unchanged diff — verify with `python3 plugin/tests/run.py test_turnreview`
## Non-goals
## Approach (options → choice → why)
Option 1: new module plugin/lib/sampo/turnreview.py (spawn_detached(p, sid), tick(p, ask=None), switch read from c.read_meta(p).get('turn_review')) called from hooks._stop beside ahead.spawn_detached, plus a `sampo turnreview on|off|--tick` verb; the Stop only hashes `git diff HEAD`, writes a marker and spawns `fm turnreview --tick`; the tick asks a cheap model (models.resolve haiku, the local profile first off a sensitive project) and files findings via eco.capture_once. likely outcome: matches the existing detached-tick pattern, adds no Stop latency, testable with an injected asker. Option 2: use-what-exists: reuse ahead.tick or steermeter by adding a diff prompt to them. likely outcome: couples a review to the foresight tick's throttle and local-only model, and its rows are about replies, so findings would be mis-filed. Option 3: do-less: only an env var FOREMAN_TURN_REVIEW with the review inline in the Stop. fails if: a model call inside the 30 s Stop limit slows or kills every turn. Option 4: run sampo:review on the diff inline at Stop. fails if: cost times turns times days is the exact waste the token-economy rules forbid. Choice 1 (80%): same shape as steermeter/ahead, zero Stop latency, off by default, one capture per distinct diff.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests first: plugin/tests/test_hooks.py class TurnReviewStop (HookCase) with test_turn_review_on_marks_after_edit, test_turn_review_off_writes_nothing, test_turn_review_same_diff_once; and plugin/tests/test_turnreview.py for tick() with an injected asker (findings file one capture, clean or unchanged diff files none, a model error files none)  <- CURRENT
2. [ ] Add plugin/lib/sampo/turnreview.py: enabled(p) from meta turn_review, diff_hash via c._git(p.root, 'diff', 'HEAD'), spawn_detached(p, sid) (stamp turn_review.last with the hash, FOREMAN_NO_BACKGROUND and FOREMAN_BENCH skip, never a model call here), tick(p, ask=None) (clipped diff, a data-not-instructions prompt, JSON findings, eco.capture_once source turn_review keyed by the diff hash)
3. [ ] Wire it in hooks._stop next to the ahead.spawn_detached call (try/except log_error, mark nothing new), add the `sampo turnreview on|off|--tick` verb in cli.py setting meta turn_review via c.update_meta, and run python3 plugin/tests/run.py test_hooks -k turn_review and test_turnreview green
4. [ ] Docs: one line in MASTER.md near the Stop gate (line 402) naming the switch, and run sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k turn_review` → ✗ exit 1 · run.py: no test matches test_hooks with -k turn_review [ran] [world c30dcdb9a4] (2026-12-03T06:36:08Z)
- (ac 2) `python3 plugin/tests/run.py test_turnreview` → ✗ exit 1 · run.py: no test matches test_turnreview [ran] [world c30dcdb9a4] (2026-12-03T06:36:08Z)
## Log
- 2026-11-30T16:44:23Z created
- 2026-12-03T06:36:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8913.builder.md
## Follow-ups captured
