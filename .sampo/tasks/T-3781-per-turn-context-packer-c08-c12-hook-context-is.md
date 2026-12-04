---
id: T-3781
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: user
created: 2026-11-08T00:02:02Z
updated: 2026-12-03T06:00:56Z
base: 559aad83b125bf774040adfb664bdd3daac7f80f
base_tree: 59dee6ba28906d722ce51f04a6a3352e28582e58
lane_born: 2026-12-02T17:24:44Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T08:58:02Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-3781
lane_branch: foreman/T-3781
start_refused: your HEAD 559aad83b125bf774040adfb664bdd3daac7f80f and the brief's base 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2 have diverged: stop and report both commits (nothing was focused)
review_tree: 59dee6ba2890
changes_asked: a1e867677e8b67d92
changes_asked_at: 2026-12-02T17:35:55Z
changes_asked_tree: 59dee6ba2890
builder: 2026-12-03T06:00:56Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Per-turn context packer (C08, C12). Hook context is cut by plain truncation at the…
## Raw request
> PERFORMANCE: Per-turn context packer (C08, C12). Hook context is cut by plain truncation at the budget (hooks.py:867); rank candidate notes by value per character (credit from whether a note was used: lib.py:1232 injection counts, core.py:4435 hint-ignored) and pack the best under the budget, embedding similarity to the prompt when an embedder answers. DONE-WHEN: fewer context characters per turn at equal or better note-use rate, measured over a replay of a day's sessions.
> CONTEXT: From T-3765's brainstorm (research note brainstorm-2026-11-07-ai-pipelines: 500 ideas, 40 grounded clusters). The user asked why Sampo never used embeddings or rerankers though its code names them as the upgrade, what to add beside the classifier, what else AI and pipelines could do, and for quality output without needing failures or feedback first. Every feature degrades cleanly without Ollama or a GPU, keeps hook latency budgets, and is eval-gated: switched on only where it measurably wins.
## Interpretation
- Reading 1 (chosen): the packable notes on this SessionStart path are the leads rows (hooks.py _lead_rows ~2624, built by _leads_note ~2784), not the tail lines. _lead_rows stops at the first row that overflows the room (break), so one long row hides every shorter row ranked after it. Pack the rows in rank order and skip an overflowing row for the next that fits, so more leads survive in the same room. Rows stay whole; the count line names what was left out. T-6342 already made the tail and addons whole-line; the remaining cut is here. - Reading 2 (ruled out): rank by credit from the card injection counts (lib.py stats, ~1232) or the hint-ignored counts (core.py hints_quiet ~9305). Ruled out: those count cards and Next hints, not lead rows, so they cannot rank a row.
## Assumptions (confidence)
## Acceptance criteria
- [ ] under the budget, the packed notes are the highest credit per character — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] a note larger than the budget is dropped whole, not cut mid-line — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] a lead row too big for the room no longer hides the shorter rows ranked after it, and each packed row stays whole — verify with `python3 plugin/tests/run.py test_hooks -k PackByRank`
- [ ] Per-turn context packer (DONE-WHEN, measured on a fixed room): the leads note packs at least as many ranked rows as before, and never more bytes than the room — verify with `python3 plugin/tests/run.py test_hooks -k PackByRank`
## Non-goals
## Approach (options → choice → why)
1) use what exists: _lead_rows keeps its rank order and its _lead_row sizes; only the break becomes a skip. Likely outcome: more of the ranked leads show in the same room, cap unchanged. Fails if: a skipped row leaves the list out of strict best-first order, so the head's 'best first' wording must be checked. 2) credit-ranked: rank rows by how often past replies named the lead (_lead_named ~2651). Likely outcome: no per-lead credit is stored at session start, so it needs a new ledger write on the reply hot path, which the cost rule rejects. 3) do less: keep the break and close T-3781 as served by T-6342's whole-row packing. Likely outcome: no change in note use; the fewer-characters-at-equal-use goal stays unmeasured. Choice 1 (70%): skip the overflowing row and take the next that fits, in rank order; it reuses the existing sizes and order and is the smallest change that stops the hidden-row loss.
## Risks and rollback
Greedy packing may drop a long valuable note for two short ones; acceptable at this budget. Rollback: restore truncation.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_cost.py, plugin/lib/sampo/lanes.py, CHANGELOG.md; past FIXes T-6441, T-6668, T-6689, T-6705, T-6706.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_hooks.py add class PackByRank with a case: three lead rows in rank order where the first is longer than the room and the second and third fit; assert _lead_rows keeps the second and third. It fails now because the break stops at the first.
2. [x] In plugin/lib/sampo/hooks.py _lead_rows: replace the break with a skip (continue) for a row that does not fit; keep rows whole and keep the count-line loop; update the head's 'best first' wording only if a skip makes it false.
3. [ ] Run python3 plugin/tests/run.py test_hooks -k PackByRank and python3 plugin/tests/run.py test_hooks -k Lead (existing lead tests must stay green).  <- CURRENT
4. [ ] Close with `sampo task finish` and the lens 'edge: a row that overflows is skipped and the count line names it, and no row is cut mid-line'.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k PackByRank` → ✗ exit 1 · Ran 2 tests in 26.1s (1 jobs, 14 at a time; slowest: PackByRank 0s; cpu 1.4 s; waited 24 s of 26 s wall for a slot (91%), 24 s summed over jobs) / FAILED (1 classes: test_hooks.PackByRank) [ran] [tree d47adbab724e] [world c30dcdb9a4] (2026-12-02T09:00:27Z)
- (step 2) `python3 plugin/tests/run.py -k PackByRank test_hooks` → exit 0 · Ran 2 tests in 22.4s (1 jobs, 14 at a time; slowest: PackByRank 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree e20c29a3d738] [world c30dcdb9a4] (2026-12-02T09:02:12Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → ✗ exit 124 · not run class: test_doctor.Checks / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-02T09:02:46Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks` → ✗ exit 124 · not run class: test_doctor.Checks / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-02T09:02:46Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k PackByRank` → ✗ exit 1 · run.py: no test matches test_hooks with -k PackByRank [ran] [world c30dcdb9a4] (2026-12-02T09:02:46Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k PackByRank` → ✗ exit 1 · run.py: no test matches test_hooks with -k PackByRank [ran] [world c30dcdb9a4] (2026-12-02T09:02:46Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k PackByRank` → ✗ exit 1 · run.py: no test matches test_hooks with -k PackByRank [ran] [world c30dcdb9a4] (2026-12-03T06:00:28Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k PackByRank` → ✗ exit 1 · run.py: no test matches test_hooks with -k PackByRank [ran] [world c30dcdb9a4] (2026-12-03T06:00:28Z)
## Log
- 2026-11-08T00:02:02Z created
- 2026-12-01T03:51:58Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-12-02T08:57:56Z lane: ~/.claude/foreman.lanes/T-3781 on foreman/T-3781
- 2026-12-02T08:58:02Z focused
- 2026-12-02T08:58:02Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T08:58:25Z focused
- 2026-12-02T09:03:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3781.builder.md
- 2026-12-02T17:08:30Z builder stopped: lane ~/.claude/foreman.lanes/T-3781 removed, work kept on foreman/T-3781 — recovery 2 of 2: stalled 15+ min
- 2026-12-02T17:08:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3781.builder.md
- 2026-12-02T17:24:44Z lane: ~/.claude/foreman.lanes/T-3781 on foreman/T-3781
- 2026-12-02T17:24:51Z blocked: fm run: its lane start was refused: your HEAD 559aad83b125bf774040adfb664bdd3daac7f80f and the brief's base 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2 have diverged: stop and report both commits (nothing was focused)
- 2026-12-03T05:56:45Z lane removed: ~/.claude/foreman.lanes/T-3781 (branch foreman/T-3781 kept: not merged)
- 2026-12-03T05:58:08Z unblocked
- 2026-12-03T06:00:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3781.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8369 [FIX M, active, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guar…
- T-6688 [FEATURE L, planned, 5 steps] Batch: Pre-show critic from the user's own ste…; 'Would Sampo have caught it' exam (C18)…; FEATURE: an overseer keeps t…
- T-6342 [PERFORMANCE M, done, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extract…
- decision 2026-10-22: Slate: round 1 = T-1488..T-1506 (19 tasks over clusters 1-11), round 2 = T-1507..T-1519 (clusters 12-24); skipped: clusters 25-26 (built already, or…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
