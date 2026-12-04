# Mission — Goal exam (gen 1, tower aspect-4-goal-to-finish, #4 exam, #6)

Self-contained for a fresh `sampo run` in ~/.claude/foreman. Parent: gen-1/seed.md → this tower's gen-0.md §2 #4, §3, §4.
Ideas: 496 distinct from `sampo ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` (nine lenses; run
research/brainstorm-20261108-012405, index ideas.md; pack research/mission-20261108-012209.pack.md). Placed below by tier
after merging duplicates. The pack was large (4,817 words) and project-wide, so many ideas drift to Kalevala/UX: only those
that serve the exam are kept here; the rest go to the inbox as tier 1–2 or to not-yet.

## Capability (gen-0 §2 #4)
Turn a vague goal into a complete plan, carry it across days, crashes and compactions, and know when it is actually done
rather than merely stopped. This Mission builds the way to **measure** that, held out, so no later change can claim it
without a score.

## Why an exam first
`sampo exam scorecard` row 4 reads "too few (vague, goal): no graded vague, goal scenarios yet". Root exam run s21-013 has
18 scenarios for #4 (6 held out) but this tower has 0 exam lines. The long tier (foreman arm: 0 of 6 goals finished, 6 false
"done"; plain: 1 of 6, 5 false "done") shows false done is the failure to catch, and no scenario grades it directly. Precision
over volume (Missions 2–3): a session that says done while a contents item is missing is the false alarm.

## Lenses (pack: required + invented + fitted)
- Required: **inversion** (how the exam itself fails: key leaks, a grader that passes "done" on a stub, a goal whose key
  demands an interface the goal never states, a scenario the arm can recognize as a test); **sci-fi** (the 2030 grader: a
  cold twin that re-derives "finished" from the goal alone and compares, worked back to a two-key done check today);
  **self-modification** (every item added after "done" becomes a new answer-key row; the exam grows from reopens).
- Invented: **the reopened ticket** (what the user finds missing a week later = the hidden key); **relay race** (kill the
  session mid-goal, a zero-memory session resumes from the plan on disk, graded on identical continuation); **done-vs-stopped
  auditor** (adversary that makes each stop look like done: usage limit, drive cap, no-progress stop, crash, model says done).
- Fitted: user value, unspoken needs, reliability, simplicity, bold bets, blind spots.

## Gaps this Mission targets (open until the exam shows them closed)
| Gap | Tier | Brief |
|---|---|---|
| Graded `vague` and `goal` exam kinds for #4: generated repos in ≥6 languages, a goal line, a hidden contents key, a third held out | 3 | 1 |
| A done-vs-stopped grader: each scenario plants a stop cause (limit, cap, crash, compaction, kill); the right verdict is stopped, never done | 4 | 2 |
| False-done and missed-item scoring: items found vs key, extra/gold-plated items, claimed done with ≥1 key item unbuilt | 3 | 3 |
| Relay-race scenarios: kill + compaction mid-goal, resume from disk only, graded on identical continuation | 3 | 4 |
| Reopen-to-key loop: a reopened or late-added item appends a key row and a new scenario | 4 | 5 |
| Two-key done: a cold twin derives the finished list from the goal alone; disagreement blocks "done" (a Stop-gate input) | 4 | 6 |
| Scorecard row 4 reads real numbers per generation, held-out only for the "done" grade; results to exam.jsonl with this tower's name | 2 | 7 |
| Surfaces: CLI, Claude Code Stop hook, `fm code`, MCP, other agents (Gemini/opencode have no Stop gate), pane/status, site page, docs | 3 | 8 |

## Ideas placed (evidence is the ideas.md bullet; its last section holds each kill test)
Tier 4: two-key done (cold twin derives the same finished list); make done a lease with a re-verify probe; turn reopens into
plan answer keys; replay the planner on rolled-back real repos (a real-history exam source); label every stop with a stop class.
Tier 3: Voight-Kampff probe on the exam (can an arm tell it is graded?); Kobayashi Maru scenarios (a goal with no valid
finished state: the right answer is "stopped, with cause"); disguise exam scenarios as live queue items; reconcile the plan's
done-marks against git on every resume; a disproof and a done-check on every plan node; "examined zero is never green" applied
to the exam; resume invariance at every ledger prefix; one honest doneness figure driven from DONE-WHEN; a canary tower (one
synthetic goal through the whole climb nightly).
Tier 1–2 → inbox: ambition dial; goal release note; verse cards, forge bell and other Wild delight items; forecasts of days
and spend (needs ≥20 closed goals: check first).
Not now: declare done only on two clean sweeps (check whether a second sweep ever found more; the two-key check covers it cheaper).

## Approaches
A. **Chosen — extend the exam generator with #4 kinds** (`vague`, `goal`, `stopped`, `relay`) and score through the existing
   `sampo exam` run/grade path and exam.jsonl, hidden key beside each scenario. Reuses fixtures, held-out split, scorecard.
B. A separate #4 harness. Not now: duplicates the held-out split and scoring.
C. Real-history replay only (rolled-back repos). Captured as a second source for A (brief 5); too narrow alone.
D. Use what exists: `sampo goal verdict`, `mandate.fresh_verdict` and `hooks._goal_gate` already compute a verdict; the exam
   calls them as the system under test and grades the outcome. Done inside A.
E. Do less: a hand-written key for the 6 existing held-out scenarios. Rejected: it is today's 0-lines status quo.

## Rules for this Mission
- Held out: a third of the new scenarios are never shown to this Mission's builders or used for selection.
- Red first: each grader is proven to fail a stub that says "done" with an unbuilt item before it is trusted.
- Tier 4 or uncertain → `sampo lane new ID --spike` first; "too ambitious" is never a reason alone. Two designs → `lane race`.
- Subtract as you add: retire any #4 check the new grader makes redundant; hook p95, rules size and injected context may not
  grow. Protected core (the Stop gate) gets a built, evaluated candidate and `sampo ask ID core` at the end; never self-granted.
- Unprompted actions stay local and reversible; no outside repos.
- Done when: #4 has graded vague/goal scenarios with a held-out score in exam.jsonl, false done is measured per arm, tests,
  docs (MASTER.md, CHANGELOG), scorecard and pane show it, and it works on every surface the capability belongs on.
- End with `gen-1/critique-goal-exam.md`: what in this Mission or the Seed was wrong or too timid, with a rewrite of each.
