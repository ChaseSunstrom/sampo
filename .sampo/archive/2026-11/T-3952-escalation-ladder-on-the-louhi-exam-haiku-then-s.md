---
id: T-3952
type: RESEARCH
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/louhi.py]
depends_on: []
source: genesis
created: 2026-11-08T17:11:18Z
updated: 2026-11-11T08:56:33Z
builder_model: sonnet
base: 525e41615d5afa9b5d0efd027630da2fffa07f36
base_tree: 4f89064e388d8a21d2ac4260c48abb596e6bb689
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-08T18:34:15Z
plan0_scope: [plugin/lib/sampo/louhi.py]
builder_returned: 2026-11-08T18:54:04Z
verified: strong
unproven: [meaning, research-uncited]
---
# RESEARCH: Haiku-Sonnet-Opus escalation ladder against all-Sonnet on the Louhi held-out third
## Raw request
> RESEARCH: Escalation ladder on the Louhi exam: Haiku, then Sonnet on a failed hidden check, then Opus; compare with all-Sonnet on the held-out third. DONE-WHEN: a note reports pass rate and tokens per pass for both arms with n per arm, and a verdict on routing. @plugin/lib/sampo/louhi.py
## Interpretation
Reading 1: measure, do not build. On one exam run's holdout scenarios (louhi split holdout, the held-out third), arm A answers every scenario with a plain session on sonnet; arm B answers with haiku, re-answers only the scenarios whose hidden-key grade failed with sonnet, and those still failing with opus (louhi.run_agent has the ids= filter the loop already uses). Report pass rate, cost per pass (each answer carries cost in USD, the token proxy; add token counts if the session result has them) and n per arm, then a routing verdict. Reading 2 (ruled out): changing louhi.py to grow a ladder arm, because an A/B must run before the harness is changed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a research note exists with pass rate, cost per pass and n for both arms and the failed-then-escalated counts — verify with `sampo research show louhi-ladder`
- [x] the task has a Decision section naming a routing verdict (keep all-Sonnet, adopt the ladder, or need more n) — verify with `set -o pipefail; sampo task show T-3952 | grep -A2 '## Decision' | grep -qi 'sonnet\|ladder\|more n'`
## Non-goals
No change to louhi.py or to model routing; the note only recommends.
## Approach (options → choice → why)
1) do less: n=10 holdout scenarios per arm, one language. fails if: n is too small to tell the arms apart, the verdict is 'inconclusive, need N'. likely outcome: a direction, not a decision. 2) use what exists: sampo exam gen/run/grade with --agent plain --model, --split holdout, --limit, --budget, louhi.run_agent(ids=...) called from a throwaway script in the scratchpad, the answers' cost field and sampo exam scorecard for pass rates. fails if: a haiku session cannot emit the findings JSON (louhi re-asks once, counted as a fail), which is itself a result. 3) full: the whole holdout in all six languages, three repeats. fails if: it burns the weekly budget (sampo budget caps spend). Choice 2 (80%): the exam is the existing hidden-key check; Reading 2 ruled out since building before measuring repeats the T-3949 lesson.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_exam.py, plugin/lib/sampo/cli.py, plugin/tests/test_louhi_models.py, plugin/tests/test_mint.py, plugin/tests/test_exam_smith_findings.py; past FIXes T-2950, T-2961.
## Execution prompt
Read plugin/lib/sampo/louhi.py: SESSIONS (foreman, plain, genesis), run_agent (~4333, takes model, split, limit, budget, ids), _session_arm (~3926, returns cost per answer), the loop's use of ids= (~4268). Use sampo exam --help for gen/run/grade. Spend is real: keep n small, set --budget, check sampo budget first, run arms one after another (an exclusive lock refuses two at once). Report n beside every rate and say when n is too small for a verdict. File the note with sampo research add louhi-ladder before reporting; a note left only in the tree is lost.
## Steps
1. [x] Check budget and a clean slate: sampo budget, sampo exam status, sampo exam runs; gen or reuse one run with its holdout (sampo exam gen --seed N --per-kind 3) and record its id and the holdout count in the note
2. [x] Arm A: sampo exam run RUN --agent plain --model sonnet --split holdout --limit N --budget B then sampo exam grade RUN; copy the per-scenario pass and cost out before arm B reuses the agent name (run_agent wipes the agent's previous answers)
3. [x] Arm B: a scratchpad script (not committed) calling louhi.run_agent(p, RUN, 'plain', split='holdout', model='haiku'), grade, then re-run only the failed ids with sonnet, grade, then the still-failed with opus, summing cost per scenario across rungs
4. [x] Write the note with sampo research add louhi-ladder --from-agent FILE (state, not the tree): table of both arms, n per arm, cost per pass, the verdict; then sampo task set T-3952 --section Decision --text '...'
## Resume here
## Docs impact
none: the result is the research note louhi-ladder; no tree files changed
## Verification evidence
- (step 1) `sampo exam runs` → exit 0 · s7-002 (short): 0 scenario(s), 0 held out; not graded / s0-001 (short): 99 scenario(s), 33 held out; empty gen None unstamped 2026-10-30T04:08; finders gen 1 unstamped 2026-10-30T23:56; foreman gen No [ran] [tree 946864fa6e16] [world 3c28630d6b] (2026-11-08T18:35:17Z)
- (step 2) `python3 .fm-scratch/ladder.py A` → ✗ exit 1 · + (f" (pid {who[1]}, model {who[2]})" if who else "") + ": run arms one after another") from None / ValueError: another sampo exam run of s52-040 plain is running (pid 1506953, model haiku): run arms [ran] [tree 946864fa6e16] [world 3c28630d6b] (2026-11-08T18:43:43Z)
- (step 2) `sampo research show louhi-ladder` → exit 0 · Verdict: keep all-Sonnet is not supported; adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions and drop the Opus / rung; need more n (other languages, 3 repeats) before changing mo [ran] [tree 4f89064e388d] [world 3c28630d6b] (2026-11-08T18:53:46Z)
- (step 3) `sampo research show louhi-ladder` → exit 0 · Verdict: keep all-Sonnet is not supported; adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions and drop the Opus / rung; need more n (other languages, 3 repeats) before changing mo [ran] [tree 4f89064e388d] [world 3c28630d6b] (2026-11-08T18:53:47Z)
- (step 4) `sampo research show louhi-ladder` → exit 0 · Verdict: keep all-Sonnet is not supported; adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions and drop the Opus / rung; need more n (other languages, 3 repeats) before changing mo [ran] [tree 4f89064e388d] [world 3c28630d6b] (2026-11-08T18:53:47Z)
- (ac 1) `sampo research show louhi-ladder` → exit 0 · Verdict: keep all-Sonnet is not supported; adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions and drop the Opus / rung; need more n (other languages, 3 repeats) before changing mo [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T18:56:17Z)
- (ac 2) `set -o pipefail; sampo task show T-3952 | grep -A2 '## Decision' | grep -qi 'sonnet\|ladder\|more n'` → exit 0 · (no output) [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T18:56:17Z)
- (audit intent) `read research louhi-ladder: table, n per arm, escalated counts, the equal-attempts control and the limits section; checked the Decision against the criteria` → criteria met; the verdict adopts Haiku-then-Sonnet for exam-style plain sessions only and defers wider routing until more n (T-3986) [tree 62202a2f16e4] (2026-11-08T18:56:17Z)
- (audit edge) `read research louhi-ladder: table, n per arm, escalated counts, the equal-attempts control and the limits section; checked the Decision against the criteria` → 21 vs 17 is about one standard error at n=35, one seed, python only; the note says so and the follow-up T-3986 reruns it wider [tree 62202a2f16e4] (2026-11-08T18:56:17Z)
## Log
- 2026-11-08T17:11:18Z created
- 2026-11-08T18:30:25Z planned from capture
- 2026-11-08T18:30:30Z criterion 2 verify: `sampo task show T-3952 | grep -A2 '## Decision'` → `set -o pipefail; sampo task show T-3952 | grep -A2 '## Decision' | grep -qi 'sonnet\|ladder\|more n'`
- 2026-11-08T18:30:30Z criterion 2 text: the task has a Decision section naming a routing verdict (keep all-Sonnet, or adopt the ladder, or need more n) → the task has a Decision section naming a routing verdict (keep all-Sonnet, adopt the ladder, or need more n)
- 2026-11-08T18:33:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3952.builder.md
- 2026-11-08T18:34:15Z focused
- 2026-11-08T18:34:15Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-08T18:56:13Z scope: ANDON.md (deleted) and .fm-scratch/ were the builder's throwaway A/B scripts and drafts in its lane, never committed; the note lives in research state
- 2026-11-08T18:56:22Z done
- 2026-11-11T08:56:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa592bfa938b84d06
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and
- T-2908 [FEATURE M, done, 4 steps] Uplift part 1: Louhi's exam runs Smith on a local model (sampo exam run RUN --agent smith --model PROFILE) in every scenario, graded li…
- research draft-mission-exam-gen1: Task: T-2079 (fm exam). Site: T-2080 (this tower on the site).
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- the similar finished task took 4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfgate.py
## Decision
Adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions (21/35 pass at $0.060 per pass vs all-Sonnet 16/35 at $0.129, and 17/35 at $0.187 for Sonnet given a second try); drop the Opus rung (0 of 14 rescued for $1.89); need more n (one language, one seed, n=35) before changing routing elsewhere. Note: research louhi-ladder.
## Lessons
- Compare a ladder with an equal-attempts control, not only the single-shot arm, or a retry effect passes for a routing effect.
## Plan gaps
- failed first: step 2 Arm A: sampo exam run RUN --agent plain --model sonnet --split holdout --limit N --budget B then sa…
## Files touched
- ANDON.md
- .fm-scratch/ladder.py
- .fm-scratch/control.py
- .fm-scratch/louhi-ladder.md
