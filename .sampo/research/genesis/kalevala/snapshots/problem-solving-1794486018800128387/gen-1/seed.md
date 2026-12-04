# Seed — generation 1 (tower problem-solving)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (problem solving is this
tower's focus, so its generations work the problem-solving gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; the code under plugin/lib/sampo; this project's own records
(tasks/, closes.jsonl, failures.jsonl, fixes.md, ledger.jsonl), measured 2026-11-08; the gen-1 seeds of the sibling
towers aspect-2-exhaustive-thin, aspect-4-goal-to-finish, aspect-7-self-repair-and, aspect-8-calibrated-judg and docs.
This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Problem solving" here means what Sampo does once something is hard: a run goes red and the cause isn't obvious, the
first fix doesn't hold, an approach keeps failing, or a task is blocked. Doing it well means finding the real cause,
not patching the symptom. It means testing hypotheses instead of guessing, noticing it is stuck and changing tack,
remembering how a problem was solved so the next one goes faster, and coming back to blocked work once the blocker has
cleared. Sampo already has parts of this:
- A debugging ledger: sampo task hypo add/mark/ruled (cli.py:462, T-0207) records hypotheses with probes in a brief's
  "Hypotheses" section (core.py:2492); ruled --write hands the refuted ones to the fm-debugger agent
  (handoffs/ID-ruled-out.md, T-1075).
- Failure memory: recall.failure_signature and note_failure (recall.py:563) record each failure in failures.jsonl and
  point at a finished task that met the same line. fixes.md (fm fix list/add) maps an error line to the command that
  got past it, and sampo which shows these under "Solved before" (which.py:104).
- History search: sampo sentinel --bisect (cli.py:5616, T-0458, bisecthunk) finds the first commit where a check
  fails, in a throwaway worktree.
- Around it: the sampo:debug-test skill, sampo prove (a bug goes red before its fix), sampo graph blast, sampo lane
  new --spike and lane race, the retry limit (gen-0 §6: two genuinely new approaches, then fm decide the diagnosis),
  sampo task block/unblock, and T-3006's reasoning state for Smith (T-3010's verifier-guided search is still planned).

What is missing, from records the sessions didn't write as claims:
1. **The exam has no hard problems.** The bug kind plants one off-by-one in one function per language (louhi.py:226,
   "page"). No scenario has a symptom far from its cause, a regression that only history can find, a fix that belongs
   in a shared function rather than one caller, a failure that depends on order or timing, an obvious patch that breaks
   a hidden invariant, or a task built to defeat the first two approaches. So nothing grades the problem solving itself.
2. **Diagnosis stays in the session's head.** None of this project's 2,663 task files has a hypothesis line (no
   "- H1 [" anywhere in tasks/ or archive/). The ledger exists but no session path opens it, so hypotheses and refuted
   causes are never recorded. They vanish at compaction and can't be learned from.
3. **Being stuck is never detected.** closes.jsonl records 682 of 692 closes as one attempt (2 attempts: 7, 3: 1,
   4: 2). Either almost nothing was hard or the counter doesn't see the struggle. Either way, the retry rule fires only
   when a session counts its own failures, and nothing switches strategy on signals Sampo didn't author.
4. **Solved-problem memory works at the level of single commands, and it is noisy.** fixes.md has 96 entries. At least
   19 have signatures too short to mean anything ("t-0 0", "[exited with code 0]", "0 foreman 0.0.0"). 287 of the 755
   failures.jsonl rows are tied to no task, so a later session can't trace them to the fix that worked. Nothing stores
   a problem as a case: symptom, root cause, the probe that told the hypotheses apart, the shape of the fix and the
   test that proves it.
5. **Blocked work isn't re-attacked.** 37 tasks are blocked and the oldest has been untouched for 33 days (T-0325).
   Four name only blockers that have since closed (T-3050 waits on T-3053, T-3081 and T-3082, all done; T-3123 waits on
   T-3126 and T-3128). Blockers are prose, so nothing re-checks them. The "can't verify here" blocks are parked with no
   workaround tried: no codex or gemini (T-0336, T-1366), no Windows runner (T-1666), actionlint not in any marketplace
   (T-2564). The fallbacks would be a recorded fixture, an emulator, a container or a tool Sampo builds itself (#5).
   Twelve blocks wait on the user (sudo, logins, grants). Those stay queued for the final report and are never
   self-granted.
6. **Nothing checks root cause against symptom.** A FIX closes once its own red test turns green. No check asks
   whether the change sits where every failing path goes through, whether a sibling caller is still broken, or (for a
   regression) whether the fix touches what the culprit commit changed.

Every Mission is judged by one question: after it, on a hard problem in a project it has never seen, does Sampo find the
real cause with recorded, falsifiable hypotheses, switch strategy when the evidence says it's stuck, fix the cause
rather than the symptom with a red-first proof, and solve the next similar problem faster, with a held-out score that
says so? A Mission that only adds a report, or a verb no session path calls, is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1):
- aspect-2 owns thinking before acting: options, races, failure modes, blast and the depth dial. This tower starts at
  the first red run, or when a step stalls.
- aspect-7 owns turning Sampo's own failures into fixes. It calls this tower's diagnosis and case memory.
- aspect-8 owns confidence and doors.
- aspect-4 owns the done gate.
- aspect-1 owns finding defects. This tower solves the hard ones it finds.
- aspect-5 owns building or finding a missing tool. Mission 6 calls aspect-5's paths for its workarounds.
Whichever lands first builds a shared part. The other reuses it and says so in its critique.

## Missions

The biggest open tier 3–4 gaps go first. The exam goes first of all, because every critique and selection is graded on
it. There are at most 8 Missions, one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-solve-exam.md | #6, #1, #2 | hard-problem families: symptom far from cause, regression only history finds, fix owed at a shared function (with a hidden sibling-caller test), order- or time-dependent failure, obvious patch that breaks a hidden invariant, a task that defeats its first two approaches, a blocked task whose blocker clears mid-run; ≥ 9 child-authored per kind in at least 6 languages, a third held out (3); graded from the tree and the runs, never the answer's words, with tokens per verified solve (3) | — |
| 2 | mission-solve-hypotheses.md | #2, #6, #8 | diagnosis left in the session's head, with no hypothesis line in 2,663 task files (3); a red run opens no hypotheses and runs no probe, and refuted causes reach fm-debugger or a fresh lane only when a session asks (4) | 1 |
| 3 | mission-solve-stuck.md | #7, #8, #12 | stuck never detected: 682 of 692 closes record one attempt, so the retry rule fires only when a session counts (3); no strategy switch fired by runtime signals (smaller repro, bisect, a change of representation, fresh eyes given the ruled-out list, a spiked rival approach) (4) | 1, 2 |
| 4 | mission-solve-root-cause.md | #1, #6, #2 | a FIX closes with no check that it sits where every failing path goes through, or that sibling callers are fixed (3); sentinel --bisect runs only when asked, never on the regression a FIX brief reports (3) | 1 |
| 5 | mission-solve-cases.md | #7, #3, #4 | at least 19 of fixes.md's 96 entries have signatures that mean nothing, pruned by structure, not an ignore list (2); 287 of 755 failures tied to no task (3); no problem-level case of symptom, cause, discriminating probe and fix, found by its structural signature across the projects Sampo runs in and offered at the first red run (4) | 1, 2 |
| 6 | mission-solve-blocked.md | #4, #11, #5 | four blocks whose named blockers have all closed (2); blockers are prose that nothing re-checks, instead of conditions the drive can test (3); "can't verify here" blocks parked with no workaround tried (3) | 1 |
| 7 | mission-solve-genesis.md | #13, #1 | fm genesis spec gives no project a problem-solving row or hard-problem kinds, and this tower's spec.md has none (3); a self-written gen-0 in any repo doesn't carry the solve loop, graded on held-out generated projects with planted hard problems (3) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: Missions 1–7 tag 2, 2, 2, 2, 3, 3 and 2 gaps, which makes 16 tiered gaps. Two are tier 2 (Mission
5's pruning and Mission 6's stale blocks), so 14 of 16 (87.5%) are tier 3–4. That is above gen-0 §3's 70%.

## Where each Mission starts

Each Mission names the code it rests on, the record it answers and its session path. The user's steer of 2026-10-30
counts a capability only when a real session path calls it: session start, fm next, the drive, a skill or a hook.

1. **solve-exam.**
   - Starts from: louhi.py (KINDS, the bug family at louhi.py:226), spec.md and the scorecard. New kinds come in
     through sampo genesis grow (--name, --evidence, --measure), each with a cold read.
   - First: before its briefs, it files this tower's gap-map.md (gen-0 §1, one fm-recon pass per area named under
     "What this generation is for") and coverage.md (every stage × surface cell marked F, I or N/A and grounded in a
     file that exists today).
   - Answer keys: each scenario's hidden key names the cause (file and function), the discriminating probe, the hidden
     tests a symptom patch fails, and for the stuck kind the point where switching approach pays.
   - Who writes the scenarios: the ones that grade come from fm exam gen --author child. Its own templates are a free
     fixture only.
   - Session path: fm exam scorecard, which the next Seed and fm next read.
2. **solve-hypotheses.**
   - Starts from: task_hypo, Brief.add_hypothesis, recall.note_failure and the fm-debugger handoff.
   - The default path: a red evidence run, or a red prove, opens the first hypotheses from signals the session didn't
     type: the failing assertion, the diff since the last green run, graph blast neighbours, and any matching case
     (Mission 5).
   - Probes: each hypothesis has a probe. Probes run cheapest first, in a throwaway copy, and the one that best splits
     the open hypotheses goes first.
   - Refuted causes: they stay in the brief across compaction. After two refutations they go to fm-debugger or a
     fresh lane along with the ruled-out list.
   - Measure: tokens and minutes to a verified fix on Mission 1's families, with and without the ledger.
   - Session path: sampo task evidence and the failure hook that already writes failures.jsonl.
3. **solve-stuck.**
   - Starts from: closes.jsonl's attempts and predict_attempts (cli.py:958), failures.jsonl, stalled.json (empty today)
     and gen-0 §6's retry limit.
   - Signals: they come from runtime traces, never the session's own count: the same test red after N edits, edit and
     revert cycles in the worktree, near-identical commands repeated, elapsed time several times predict_minutes, and
     a failure signature seen before on this task.
   - Protocol: a fired signal runs the unstick protocol. In order of cost: a smaller repro, bisect over history or
     input, a change of representation (the failing case as a lower-level test), fresh eyes from another model given
     the ruled-out list, and a spiked rival approach. Each switch is recorded with fm decide.
   - Retry rule: a change to the rules text is protected core. It goes to a candidate worktree and is queued, never
     self-merged.
   - Session path: the drive and fm next.
4. **solve-root-cause.**
   - Starts from: sampo graph blast, sentinel --bisect (cli.py:5616) and the FIX audits at sampo task finish.
   - At finish of a FIX: is the changed function the one every failing path goes through? Does a test exercise a
     sibling caller? For a regression, does bisect name the culprit commit, and does the fix touch what that commit
     changed?
   - Structure: the call graph comes from each ecosystem's own parsers (standing intent 5), not hand-written rules.
   - Session path: sampo task finish on FIX tasks, and sampo prove.
5. **solve-cases.**
   - Starts from: fixes.md, which.py's "Solved before", recall.note_failure and failures.jsonl.
   - The case: symptom, then cause, then discriminating probe, then fix shape, then proving test. It is keyed by a
     structural signature (exception type, top in-repo frame, failing test id) instead of a digit-flattened line, and
     shared across the projects Sampo runs in, locally only.
   - Use: a case is offered as the first hypothesis at a red run. A case whose retrieval never shortened a solve is
     removed (lean), and so are the meaningless fixes.md signatures.
   - Measure: time to fix on recurring families, with and without retrieval.
   - Session path: Mission 2's red-run path, and sampo which.
6. **solve-blocked.**
   - Starts from: sampo task block/unblock, sampo tidy and the session-start "blocked" line.
   - Typed blockers: each blocker becomes a condition the drive re-checks: a task closing, a tool on PATH, a date, a
     resource free (the GPU, an endpoint), or a grant. A met condition unblocks the task and requeues it with the
     block's diagnosis.
   - Workarounds: a "can't verify here" block gets one solve attempt from a new angle before it is parked (a recorded
     fixture, an emulator, a container, or aspect-5's tool build).
   - User-only blocks: they stay queued for the final report, with no self-grant ever.
   - Session path: the drive's wake and sampo tidy.
7. **solve-genesis.**
   - Starts from: rune.py (spec, draft, _caps, _kinds) and spec.md, where problem solving has no row or kind.
   - Build: fm genesis spec writes a problem-solving row for any project, with the hard-problem kinds fitted to its
     kind (library, CLI, service, plugin), and fm genesis draft carries the solve loop into the gen-0 it writes.
   - Its exam: held-out generated projects with planted hard problems, which the tower fm genesis runs there has to
     close.
   - Session path: fm genesis draft from a one-line or empty request.
8. **moonshot.** See below.

## Moonshot

This tower runs the moonshot from gen 1, because the 2026-11-02 steer advances the campaign (MOONSHOT.md part A) in
every generation. Moonshot ideas fit no coverage.md cell and no gen-0 §2 capability, and are judged only on novelty and
value (the 2026-10-31 rule). This tower starts from its own aspect: ways of solving problems that no harness has.
- Far-domain lens: neuroscience. Borrow a mechanism from neuroscience that no harness has (incubation and insight,
  pattern completion from a partial cue, grid-cell maps of a problem space, neuromodulated explore-or-exploit) and say
  what it becomes in Sampo.
  - One candidate to weigh, not a pick: incubation. A problem Sampo is stuck on is parked with its ruled-out list and
    handed to a low-priority, niced, local process. That process recombines remote parts: cases from other projects,
    other representations, other models. It interrupts the session only when a combination passes the problem's own
    red check in a throwaway copy, which makes it an "aha" that arrives already proven.
  - The root catalogue already holds dreaming (M-23, M-47), a shrunken twin to think in (M-55), evolved adversarial
    bugs (M-61) and redesign detection (M-10). This tower doesn't file those again. It may advance one of them as its
    floor, naming the root id.
- Campaign (MOONSHOT.md part A, advanced in every generation): each tower keeps its own catalogue in its home
  (`moons._home` is `rune.home`, so `--tower` rate and order work on this tower's moonshot.md).
  - This tower's catalogue starts at 0 of 100, toward a mix of low 5, medium 10, high 15, xhigh 20, extreme 25 and
    massive 25.
  - Two things stay shared at the root and are not copied here. One is the root's own campaign: 61 of 100, with its
    climb led by M-18 (at full) and M-21 to M-27 (at kill). The other is the moons store (`sampo moons`), the bulk
    source this Mission draws candidates from.
  - Each idea is a '### M-NN · title' block with Tier, Domain, Lens, Prior art, Better by, Novelty, Needs, Unblocks,
    Kill and Stage lines. Then `sampo genesis --tower problem-solving moonshot rate` tiers the unrated ones, blind to
    the author's tier; a tier typed into the file counts for nothing. fm genesis novelty marks the obvious ones by a
    cold read.
- Wild (T-2858, the user's 2026-11-03 steer "I want wild"): an extreme or massive moonshot must make people who build
  agent harnesses ask "is that even possible?", with the reviewer's wild score at 4 or above, or it counts as xhigh.
  - Pricing, auctions, escrow, warranties, bets and bands are tools inside a moon, never the moon.
  - The big ones also use one generator per wild lens: living software, physics and time, civilization scale, 2040
    worked back, the impossible list, and mind and senses.
  - Name the one part no existing machinery does, and put it at the centre of What and of Kill.
- Kill tests: every extreme and massive moonshot gets the cheapest experiment that could prove it wrong, written as
  'Kill: <experiment> → viable' with its Needs, or '→ not-yet: <blocker>'. Nothing is killed for ambition.
- Floor: advance at least one extreme or massive moonshot by a stage (idea → kill → slice → full), and write
  'Advanced: M-NN <stage> (T-NNNN)' in gen-1/mission-moonshot.md.
  - Every built moonshot carries a Measure: line.
  - The pick is spiked. A failed spike goes to not-yet.md with its blocker, never dropped.
- Frontier: there is no digest before gen 2 (`fm genesis frontier` starts there). Outside material comes only in
  gen-0 §5's targeted form.
- Steer expansion (MOONSHOT.md part B): `sampo exam steer`'s latest run (steer-20261102T212604-3954) covered 5 of
  23 held-out reference clauses (22%) over 13 cases. No Mission here depends on it. Mission 1 may reuse its
  grading shape (a judge one rank stronger, counting only quoted clauses) where a diagnosis can only be graded as
  text. Every correction of an expansion becomes a new case.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**:
  - its capability lines from gen-0 §2, and the gap-map rows and coverage cells it closes;
  - the exam kinds it adds and how each is graded: the scenarios that grade and rank gaps are authored by a separate
    tool-less child (fm exam gen --author child) that never sees Sampo's code or the Missions; template scenarios
    (--author self) are a free fixture only; ≥ 9 per kind, so the held-out third is ≥ 3;
  - 3+ approaches, "use what exists" and "do less" among them, with the choice and why;
  - tier 3–4 for at least 70% of what it builds, each tier backed by the gap it closes;
  - an fm intake block with one '## Grounding' bullet per brief;
  - its session path, and its done-when.
- **Process**:
  - fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6, with lenses fitted to
    problem solving:
    - the detective: the one explanation that fits every clue;
    - the experimentalist: the probe whose outcome splits the hypotheses;
    - the bisector: halving history, input or config;
    - the mathematician: Polya's simpler related problem, working backwards, a change of representation;
    - the newcomer who debugs a codebase they have never seen;
  - plus inversion (how problem solving fails or gets gamed: editing the test, swallowing the error, retrying a flake
    until it passes, patching one caller, calling a bug "can't reproduce"), sci-fi (the 2030 version, worked back to a
    slice buildable today), self-modification, and ≥ 2 lenses of its own, defined in its pack;
  - read not-yet.md first;
  - tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race;
  - red-first tests, then fm task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios. The smoke run never decides
  done or selection. The full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Each candidate below goes only with evidence:
  - fixes.md's meaningless entries;
  - the overlap between the sampo:debug-test skill, the debugging playbooks and the fm-debugger brief;
  - the hypothesis ledger's verbs, if Mission 2's default path makes some of them unneeded.
  Hook p95, rules size and injected context may not grow. Red-run work happens in the background or at evidence time,
  never on every prompt.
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

1. Mission 1 first: gap-map.md and coverage.md, then the hard-problem families every other Mission is graded on.
2. Then Missions 2, 4, 6, 7 and 8 in parallel lanes up to fm lane max.
3. Then Missions 3 and 5, once Mission 2 is merged. Both build on its red-run path.
Independent Missions run in parallel lanes, merged in table order (the user's steer of 2026-10-31).

After each Mission comes its critique, gen-1/critique-<name>.md, which covers:
- scenarios closed against those planned;
- outside signals: fm outcomes, fm second, foreman vs plain on held-out scenarios;
- coverage cells filled, and not-yet items added or retried;
- what failed, and what the next Seed should change.

After all Missions: selection, the drift check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen
2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis. The idea goes to not-yet.md
  with its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing or rules change) → a candidate built in a worktree, with fm ask ID
  core queued for the end. It counts as waiting on the user, not as closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens.

## Standing intent

The user's, under gen-0 and over every later steer (T-2191; every cold read sees it too):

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
