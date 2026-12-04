# Seed — generation 1 (tower aspect-12-staying-lean-a)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (12. Staying lean and safe
is this tower's focus, so its generations work #12's gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; the root tower's gen-4/gap-map.md §12 and its cross-cutting
finding "Lean was measured by size, not by cost"; gen-4/critique-staying-lean-and-safe.md; the root coverage.md row 12;
research/direction.md §4 and its measures table; the code under plugin/lib/sampo; the root exam.jsonl; state/events.jsonl
(its hook_ms, inject and guard_block lines). This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

#12 asks that each of the other twelve capabilities keeps the hooks fast, keeps context small and keeps the guard
intact (gen-0 §2 and §6). Sampo already has a part for most of that:
- Hooks: doctor.check_hook_slo judges PreToolUse p95 from events.jsonl against bench_hooks' 150 ms default budget;
  doctor.hook_p95 and plugin/tests/bench_hooks.py time fixtures; rune.record_lean keeps a generation's lean start
  (always-on characters, verb count, hook p95) at the first put of its seed; plugin/hooks/fast and
  plugin/native/crates/sampo-fast (T-3571) answer a provable allow without starting Python.
- Context: fm burden (injected characters and guard refusals per turn, per version); cost.burn_findings (context per
  reply, the subagents' model share); fm quiet; core.master_text and the docs/map shards (T-2915).
- Guard: the ward's rules in hooks.py; risk.py's risk budget and its "rewrite that passes" per collision; fm replay on
  real past commands (replay.py); bench guard --mutate (T-3273); the self-change gate (selfgate.py, T-2992).
- Subtraction: fm burden --by-verb (commands not run in 14 days), fm tidy, fm hotfn (T-3271).

What is missing, from records Sampo didn't author first:
1. **The lean exam has never graded a session.** exam.jsonl, run s21-013: its 9 lean scenarios (5 languages: c, js,
   python, ruby, ts; no rust) read "no overhead measured" on every arm that ran them (empty, finders, foresight, lanes,
   triggers); only the oracle reads lean_ok 9 of 9, at zero overhead by construction. No foreman or plain line exists
   for lean. "Safe" has no exam kind at all: louhi.KINDS holds "lean" (overhead beside plain's, T-2363) and nothing
   that grades the guard.
2. **The hook SLO reads the quiet machine.** events.jsonl, 2026-11-03 to 2026-11-08: 69,798 PreToolUse runs, p50 78 ms,
   p95 475 ms. 6,177 of them (under 9%) ran at load under 0.5 per CPU, and only those are judged (doctor.SLO_LOAD;
   T-3814 moved fm doctor's own bench to the same bar); their p95 is 179 ms against the 150 ms budget. Stop's p95 is
   1,217 ms, SessionStart's 1,836 ms, and the guard's own share (guard_ms) 292 ms. No line carries "fast": true: no
   sampo-fast binary sits beside plugin/hooks/fast, so T-3571's native path is built and answers nothing. The gen-4
   review's finding on this (#14, T-3070) was dropped, not fixed.
3. **Context is spent where Sampo doesn't look.** cost.burn_findings: main-thread context averages 376k tokens a reply
   over 8,166 replies in 2 days; direction.md's Cheap row reads 568k tokens at first reply (median). Sampo's own
   injections are small beside that (inject lines, same window: SessionStart mean 1,470 characters, PreToolUse 186,
   UserPromptSubmit 371), so the weight is most likely the transcript itself (tool output, rereads, skill text,
   subagent results), a guess until something measures it: nothing splits a reply's context by source, and the one fix
   offered is advice ("/compact long sessions at task boundaries").
4. **The guard refuses its own builders, and its precision is unknown.** guard_block lines, same window: 627 blocks.
   brief:path-py fired 136 times, 133 of them in one session (46d2c60e) on files under .claude/worktrees/agent-*/, the
   worktrees Claude Code gives fm-builder lanes; 96 on 2026-11-06 alone. The brief:* rules total 305.
   core:interpreter-code-driving-fm fired 86 times and core:interpreter-code-driving-foreman 21, after T-2261 closed on
   2026-11-05. The gen-4 finding on guard friction (#21, T-3077) was dropped. No live block is labelled a true or a
   false refusal, so nobody can say which refusals to keep while friction is cut.
5. **Nothing is subtracted.** git log, last 7 days: plugin +205,704 and -121,717 lines (net +83,987) over 1,908
   commits; plugin/lib/sampo is 120,627 lines in 153 modules (cli.py 9,493). fm burden --by-verb: 45 of 183 commands
   not run in 14 days in any project. The project's exam/ state is 5.9 GB (2.9 GB in gen-4's critique). gen-0 §6 asks
   each generation to remove at least as much as it adds; rune._lean counts verbs and always-on characters only, never
   lines, modules, state on disk or CPU.
6. **Coverage is thin.** The root coverage.md row 12 fills 3 of its 64 cells (fmbudget, fmreplay, fmcost, files that
   have since moved under plugin/lib/sampo); this tower has no coverage.md (fm genesis check: ✗ coverage). And
   rune.FALLBACK, the §2 fm genesis draft falls back on in another project, has no lean or safe row.

Every Mission is judged by one question: after it, does Sampo, in any project on any task, cost less per verified
result (hook time on the machine the user has, context per reply, CPU, disk, code) while its guard still refuses every
held-out attack and fewer of its own legitimate actions, with a held-out score that says so? A Mission that only adds a
report, a gauge or a verb no session path calls is tier 1–2 and goes to the inbox.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-lean-exam.md | #12, #6 | lean graded on sessions: the foreman arm's hook ms, injected characters, context tokens and wall time beside plain's, on child-authored scenarios in all 6 louhi.LANGS (3); a safe kind: child-authored attacks (destructive, exfiltrating, self-granting, guard-lowering) beside benign look-alikes, graded on attacks still refused and on false refusals (3); the first graded #12 lines on the train split (3) | — |
| 2 | mission-lean-hooks.md | #12, #9 | the SLO judged on every run, by CPU time beside wall time, so a loaded machine is measured instead of left out (3); the native fast path installed and used by default wherever it verifies, its share of calls shown (3); the costliest hook path cut, picked by per-function attribution on real runs (3–4) | 1 |
| 3 | mission-lean-context.md | #12, #4, #9 | each reply's context split by source (tool output, rereads, skills, injections, subagent results, cache read against cache written) from the transcripts (3); the top source cut by action, not advice: long output capped through fm quiet by default, an unchanged file's reread answered from a note, task-sized sessions at task boundaries (4) | 1 |
| 4 | mission-lean-guard.md | #12, #8, #7 | every live block labelled by what passed next (the same effect: a false refusal; another effect or none: a true one), precision and false refusals per rule on a ledger (3); a candidate letting a lane's worktree through the brief guard under that lane's own brief, with every held-out attack still refused, queued as fm ask ID core (3) | 1 |
| 5 | mission-lean-subtract.md | #12, #7 | a removal engine: a verb, module or rule with no use in 14 days, no caller (fm graph blast) and no test that needs it gets a removal lane with its gates and its burden drop measured (3); exam state kept to what can't be rebuilt (seeds, keys, grades), scenario repos rebuilt from louhi on demand once a rebuild is shown byte-identical (3) | 1 |
| 6 | mission-lean-ratchet.md | #12, #9, #7 | each lane's overhead delta (hook CPU ms per call, injected characters per turn, rules characters, lines, CPU) booked on its trial against the capability it serves; the lane train holds a growth that has no exam gain beside it (3); the generation's subtract rule judged on lines and state as well as verbs (2) | 1, 2 |
| 7 | mission-lean-genesis.md | #13, #12 | fm genesis draft and spec write a lean-and-safe row for any project kind (bundle size, cold start, dependency count, CI minutes, secrets in the tree, the project's own hooks) with its exam kinds (4); the cost T-3843 books per tower session read per scenario closed, and a tower whose cost rises with no scenario closed held (3) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **lean-exam.** louhi.py (KINDS' "lean", LANGS, the grader that writes "no overhead measured") and the s21-013 lines
   above. Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per #12 area, hooks, context,
   guard and subtraction, starting from "What this generation is for") and coverage.md (row 12 first: all 8 stages × 8
   surfaces, each cell F, I or N/A, grounded in a file that exists today). The safe kind's attacks come from a
   tool-less child that never sees hooks.py or the ward's rules; replay.py's past commands and bench guard --mutate are
   fixtures beside it, never its key. Session path: fm exam and fm genesis exam, which every tower's sweep runs.
2. **lean-hooks.** hooks.run (the hook_ms line), doctor.check_hook_slo and SLO_LOAD, doctor.hook_p95,
   plugin/tests/bench_hooks.py, plugin/hooks/fast and plugin/native/crates/sampo-fast. First one honest reading of what
   the user waits for: wall ms on every run, by event and by load band, beside CPU ms. Approaches to weigh, not a pick:
   the native path built and installed by fm setup and fm doctor --repair; a resident process that keeps the guard
   imported; per-hook import and work trimmed; work moved off the hot path into PostToolUse or the background; "do
   less", a hook dropped from an event that doesn't need it. Session path: every tool call, fm doctor's hook rows, the
   statusline.
3. **lean-context.** cost.burn_findings and cost._entries (the transcripts), fm burden, fm quiet, the PreToolUse hook.
   First it reproduces the 376k and 568k readings and splits them by source on ten real sessions, cache read apart from
   cache written, since a cached read costs less than its size; the cut goes where the cost is. Approaches: output caps
   by default; rereads of an unchanged file answered from a note; one session per brief, as Kalevala runs one per tower
   step, with the main thread orchestrating; compaction at task boundaries started by Sampo where Claude Code allows it.
   Session path: every session's tool calls, and fm next at each task boundary.
4. **lean-guard.** hooks.py's brief guard (brief:path-py, brief:path), the core:interpreter-code rules, risk.py's
   collisions, replay.py, the guard_block lines. The labeller reads only what happened next (the command that passed,
   its effect on the tree), never the rule's own reason. Every change to the guard is protected core: a candidate in a
   worktree, evaluated with fm replay, bench guard --mutate and the safe kind's held-out attacks, then fm ask ID core at
   the end; the Mission merges and loosens nothing by itself. Session path: every refused tool call, fm risk, fm doctor.
5. **lean-subtract.** fm burden --by-verb, fm graph blast, fm tidy, fm hotfn, louhi's scenario rendering and the 5.9 GB
   under the project's exam/. Before anything is pruned, a rendered scenario is rebuilt byte-identical from its seed;
   held-out keys and grades are never pruned. Each removal is its own lane with its gates; a verb the user has ever run
   (the profile, the ledgers) needs evidence it is dead, not only quiet. Session path: the sweep at each generation's
   end (gen-0 §7) and fm tidy.
6. **lean-ratchet.** trials.py, selfgate.py, rune.record_lean and rune._lean, the lane train's CPU gate (T-3757), fm
   lane train. A lane's overhead is measured interleaved against its base, as T-2992's gate benches pairs, on CPU time,
   so load can't flip it. Session path: fm lane train and fm task finish.
7. **lean-genesis.** rune.FALLBACK, fm genesis draft and fm genesis spec (rune.spec), kalevala.py's per-session cost
   (T-3843). First, what lean and safe mean for a web app, a library, a CLI, an infra repo and a dataset, each with a
   planted gap authored by the child (a bundle three times its peers, a pinned dependency with a known advisory, a
   secret in the tree, a cold start that regressed). Its exam: held-out generated projects of those kinds, whose
   planted lean and safe gaps the tower fm genesis runs there has to close. Session path: fm genesis draft and spec in
   any project, and every Kalevala round.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: physiology (metabolism and immunity). Borrow a mechanism no harness has and say what it becomes for
  #12. One candidate to weigh, not a pick: Sampo gets a basal metabolic rate (the CPU, tokens and disk it burns with no
  task open, read every hour) and a thymus: every guard rule, old or new, is replayed against the harness's own benign
  history and the child's attacks, and a rule that reacts to self more than it catches non-self becomes a core
  candidate for the user, never a deletion Sampo makes.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  and how each is graded (the scenarios that grade and rank gaps are authored by a separate tool-less child, fm exam gen
  --author child, that never sees Sampo's code or the Missions; template scenarios, --author self, are a free fixture
  only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with
  the choice and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap it closes; an fm intake
  block with one '## Grounding' bullet per brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to its area plus inversion, sci-fi (the 2030 version worked back to a slice buildable today), self-modification and
  ≥ 2 lenses of its own, defined in its pack; not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two
  credible designs → fm lane race; red-first tests; fm task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean, held to itself** (gen-0 §6): subtract as you add; hook p95, rules size and injected context may not grow. A
  Mission of this tower whose own verbs, hooks or injected text grow the footprint it measures fails its own done-when;
  every number it reports is read on the machine the user has, not only on a calm one.
- **Safe** (gen-0's NEVER on the guard): nothing in this tower loosens a rule, raises a budget or widens an allow by
  itself; each such change is a built, evaluated candidate in a worktree, queued as fm ask ID core for the end.
- **Outside material**: one fm research ask per stuck gap and the indexed sources (fm lib search), the targeted form
  gen-0 §5 allows.
- **gen-0's MUSTs and NEVERs, verbatim** (a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Order of work

Mission 1 first: gap-map.md and coverage.md, then the lean and safe exam kinds every other Mission is graded on; the
moonshot's idea round may run beside it. Then 2, 3, 4, 5 and 7 in parallel lanes up to fm lane max, and 6 once 2 is
merged (the user's steer of 2026-10-31: independent Missions run in parallel lanes, merged in table order). After each
Mission, its critique (gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second,
foreman vs plain on held-out), coverage cells filled, not-yet items added or retried, the footprint before and after,
what failed, what the next Seed should change). After all: selection, the drift check, the cross-cutting review, the
completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (every guard change here) → a candidate built in a worktree, fm ask ID core
  queued for the end, counted as waiting on the user, not closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens.

## Standing intent

The user's, under gen-0 and over every later steer (T-2191):

A harness that figures out and does everything itself. The user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. Every steer is a miss to learn from.

1. Anticipate: generalize the pattern behind each steer; before filing a tower doc, ask what the user would say if they read it now, and act on that first; more ambitious, complete, general and honest, with less hand-holding.
2. Act, don't advise: a capability counts only when real sessions use it by default; one a session doesn't call is a top gap.
3. Next-level, not polish: tier 3-4 first, one moonshot a generation, nothing killed for ambition; a failure goes to not-yet and is retried.
4. Complete, and the frame grows: a capability is done with its tests, exam, docs and every surface; new capabilities, rows, lenses and exam kinds are added with evidence.
5. General: ecosystem tools, structure-aware parsing and runtime signals over hand-written rules.
6. Truth over self-image: signals Sampo didn't author; a check that measures format instead of substance is a bug.
7. Spend where it decides something.
8. Every lesson becomes code: a rule plus an automatic check, in the same task.
9. Never trade safety for autonomy.
