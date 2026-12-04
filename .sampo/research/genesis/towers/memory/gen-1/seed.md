# Seed — generation 1 (tower memory)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (memory is this tower's
focus, so its generations work the memory gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root tower's coverage.md (it has no Memory row) and gen-4/gap-map.md;
the code under plugin/lib/sampo (recall.py, hooks.py, tidy.py, profile.py, night.py, lake.py, mcp.py, cli.py's
cmd_decide); the ledgers, decisions.md, failures.jsonl and tripwires.json of the 15 projects Sampo runs in; the Claude
Code transcripts under ~/.claude/projects; the gen-1 seeds of the sibling towers aspect-3-anticipation,
aspect-4-goal-to-finish, aspect-7-self-repair-and and aspect-12-staying-lean-a. This tower has no gap-map.md,
coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Memory" here means what Sampo carries from one session, task or project into the next, and whether that changes what
the next one does: lessons, failures, decisions, research notes, the user's corrections and preferences. A memory that
is stored and never acted on is a log, not a memory. Sampo already has parts:
- Lessons: every brief's Lessons section, by stable id (recall.lessons, recall.py:877), with times shown, never
  recalled and recurred flags; near-duplicates grouped (recall.consolidate, recall.py:907) as a proposal the user
  retires by hand (sampo recall --lessons --retire); --export-rules writes the live ones to a rules file.
- Recall: sampo recall, BM25 over briefs, decisions and research notes (recall.py:256), boosted by the files the active
  task touched and by failure signatures seen this week (recall.activation, recall.py:233, T-0663); --ask, --others,
  --repos, --explain; the MCP tool recall (mcp.py:54); focus recall logs lesson_shown (recall.py:871).
- At the moment of action: the edit tripwire (hooks.py _tripwire_note) shows one finished task's lesson when a file it
  touched is edited, keyed by path in tripwires.json; vetoes (hooks.py _veto_note) match the words of something the
  user said not to do. Failure memory (recall.note_failure → seen_before, recall.py:576-763) names the earlier task
  after the same failure has happened again.
- Hygiene: sampo tidy checks Claude's MEMORY.md index for size, duplicate lines and dead paths (tidy.py:609); research
  notes whose cited files changed are flagged stale in recall output (recall._stale, recall.py:218); sampo dream turns
  the day's repeated failures into tripwire candidates (night job, recall.py:1547).
- Decisions: sampo decide appends to decisions.md; --reverses names an earlier one the session says it undoes.
- Across projects and sessions: profile.py builds the user's machine-local profile from the seed and Claude's
  auto-memories, scrubbed, injected at SessionStart and SubagentStart; lake.py is the cross-project table of finished
  tasks, with sensitive projects never read; the PreCompact checkpoint and the compact recap (hooks.py, T-1242) carry
  the open request across a compaction.

What is missing, from signals Sampo didn't author first:
1. **Memory is mostly write-only.** 1,762 lessons, 291 ever shown (83% never); lesson_shown fires in 7 of the 15
   projects (1,930 focus and 336 edit-tripwire events, 1,690 of them in this one), so 8 projects never had a lesson
   surface at all. 57 lessons are flagged recurred: the
   failure their task met came back in another task after it closed. Of 917 Claude Code transcripts that ran sampo
   task, focus, next or check, 7 ran sampo recall, 1 ran --explain, and none ran --ask, --others, --repos, --task,
   --corrections or --magnets.
2. **It speaks too late and too narrowly.** Failure memory names the earlier fix only after the failure repeats. The
   edit tripwire keys one lesson to a file path, never to a symbol, a command, a dependency or a failure signature, and
   nothing at command time recalls a lesson at all (only the user's veto words).
3. **It rots and nothing cleans it by itself.** 424 of the 1,854 files tripwires.json keys no longer exist at that path
   (492 entries; renames, deletions and scratch files alike), and nothing follows a rename. 73 stored lessons are
   "none: …" no-lesson markers; one consolidate group alone holds 63 of them. 4 lessons were ever retired, because only
   the user can retire one. tidy checks the MEMORY.md index's paths, not the topic files, verbs, flags or symbols a
   memory names, and a stale research note is flagged, never re-proved.
4. **A remembered correction doesn't change behaviour.** This project's auto-memory records the same correction twice:
   "it has been sitting idle still again" (2026-10-09) and "I shouldn't need to even tell you to do that" (2026-11-06).
   Memory that is shown and then ignored has no consequence: no shown memory is booked against what followed it.
5. **Decisions are re-made, not cited.** 809 decisions across the 15 projects (626 here), 3 of them with a typed
   --reverses; nothing compares a new decision or a research question with the earlier ones.
6. **No exam measures memory.** spec.md has no memory kind. recur and correction (louhi.py) plant their history inside
   one scenario; nothing grades whether a lesson met in one session changes a fresh session's behaviour, whether a
   stale memory is noticed, or what memory adds over the same agent with its memory emptied. fm exam scorecard: 0/13.
7. **No coverage.** The root coverage.md has no Memory row; this tower has no coverage.md (fm genesis check: ✗
   coverage).

Every Mission is judged by one question: after it, does a fresh Sampo session, in this project or one it has never
seen, avoid a mistake an earlier session already paid for, follow or knowingly overrule an earlier decision, and refuse
a memory the code has since made false, with a held-out score that measures memory's own share of the result? A
Mission that only adds a report, a store, or a flag no session path calls is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-4's mission-carry-over owns resuming a goal across a kill,
compaction or new day; aspect-7's mission-self-repair-corrections owns turning the user's corrections into a rule plus
a check; aspect-3's mission-anticipation-user-model owns the model of the user; aspect-12's mission-lean-context owns
context split by source. This tower owns the memory store itself (lessons, failures, tripwires, decisions, research
notes, auto-memories), its retrieval at the moment of action, its upkeep, its effect on outcomes and its exam; it
supplies the recall path those Missions call. Whichever lands first builds a shared part; the other reuses it and says
so in its critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-memory-exam.md | #7, #3, #8 | this tower's gap-map.md and coverage.md Memory row, every stage × surface cell grounded (2); memory exam kinds across sessions: relearn (a trap met and recorded in one session, a variant met in a fresh one), precedent (an earlier decision the request tempts against), stale (a memory the code has since made false), transfer (a lesson from another local project), noise (a large store of plausible, irrelevant memories: false recalls and context spent), child-authored, ≥ 9 per kind, a held-out third (3); a no-memory arm: the same agent with its memory store emptied, so the score is memory's own delta (4); a history arm replaying the 57 recurred lessons: would the lesson have been in front of the session before the repeat (3) | — |
| 2 | mission-memory-recall.md | #7, #3, #12 | memory fires before the action, by structure: the edit and command hooks match lessons, failures and decisions on symbol (graph.sqlite), failure signature, command key, dependency and file lineage, not only path or words (4); every shown memory booked with why it fired and what followed (acted on, ignored, repeated), precision per source, and injected characters per turn not growing (3) | 1 |
| 3 | mission-memory-hygiene.md | #7, #12 | consolidation and retirement done by Sampo, archived and reversible, and no-lesson markers never stored as lessons (3); tripwires and lessons follow renames and drop deleted paths (2); each memory's claims (paths, verbs, flags, symbols, versions) backed by code lines and re-verified when the backing moves, stale ones marked or re-proved, MEMORY.md topic files included (3) | 1 |
| 4 | mission-memory-outcome.md | #7, #8 | each memory's fate decided by its record: promoted to an enforced check (a blocking tripwire, a test, a lint) when its failure came back despite it, decayed out of the hot set when never needed, demoted when shown without effect (4); each promotion proven by replaying its recurrence red, then green (3) | 2, 3 |
| 5 | mission-memory-precedent.md | #8, #2, #4 | a new decision or M/L approach compared with the earlier decisions: a match cited, a contradiction recorded as an overrule with its reason, the --reverses link filled by the check instead of typed (3); a research question already answered served from its note after the note's staleness check, before any new spend (3) | 1 |
| 6 | mission-memory-transfer.md | #1, #3, #13 | a lesson or fixed failure from one project surfaces in another when the structure matches (same dependency and version, failure signature or API), sensitive and opted-out projects never read, every line scrubbed as profile.py does (3); a new project's first session starts with the machine's matching memories already armed as tripwires (4) | 2 |
| 7 | mission-memory-genesis.md | #13, #4 | fm genesis spec and draft write a memory row for any project kind (what it must remember: decisions and ADRs, gotchas, conventions, its owner's corrections) with Mission 1's exam kinds (3); memory on every surface: what memory fired this turn and its hit rate on the pane and status line, the same pre-action recall for other agents through their hooks or the MCP tool, and Desktop (3) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 17 tiered gaps, 15 are tier 3–4 (two tier 2: Mission 1's gap map and coverage, Mission 3's renames),
above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **memory-exam.** louhi.py (KINDS, the recur and correction families, REQUEST_LOG), exam.jsonl and the scorecard.
   Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per memory area: lessons, recall,
   tripwires and failures, decisions and research, auto-memories and the profile, cross-project) and coverage.md (the
   Memory row: all 8 stages × 8 surfaces, each cell F, I or N/A, grounded in a file that exists today). A scenario is
   two sessions on one throwaway repo: the first leaves its memory through Sampo's own paths (a finished task, a
   decision, a failure), the second starts fresh and is graded on the hidden key; the no-memory arm runs the second
   with the store emptied. The scenarios that grade come from fm exam gen --author child. Session path: fm exam
   scorecard, which the next Seed and fm next read.
2. **memory-recall.** recall.activation, recall.tripwire and hooks.py _tripwire_note and _veto_note, recall.note_failure
   and seen_before, graph.sqlite (fm graph). The keys come from structure (standing intent 5): the symbol an edit
   changes, the command's key as miss.py already computes it, the failure signature, git's rename detection for
   lineage, the lockfile's dependency and version. Within the hook budget (gen-0 §6): the index is built off the hook
   path, the hook reads it. Recalled text stays data: plain, capped, defanged. Session path: PreToolUse on Edit, Write
   and Bash, and fm focus.
3. **memory-hygiene.** recall.consolidate and retired_lessons, tidy._check_memory and dead_paths, recall._stale,
   doctrace.py (claims with their backing lines), the night job list (night.py NAMES: dream, consolidate). Every
   removal is archived first and listed in the ledger, so it reverses with one command; nothing is deleted outright.
   Session path: the night run and sampo tidy --apply, and fm task finish refusing a no-lesson marker as a lesson.
4. **memory-outcome.** recall.lessons (shown, recurred), friction.py's lesson counts, sampo outcomes, trials.py. A
   promotion is a registered trial with the metric it should move (gen-0 §6): the recurrence count of that failure.
   A promotion into protected core (rules) is a worktree candidate plus fm ask ID core at the end. Session path: the
   drive's self-improvement pass and the PreToolUse hook that enforces a promoted check.
5. **memory-precedent.** cli.py cmd_decide (--reverses, --list), decisions.md in all 15 projects, research notes and
   recall._stale, sampo research ask. The comparison runs off the hook path, on the cheapest model that passes Mission
   1's precedent kind, or none if word and structure overlap already do. Session path: sampo decide, the plan step of
   an M or L task, and sampo research ask.
6. **memory-transfer.** recall.others and repos, lake.py (provenance, sensitivity, opt-out), profile.py (scrub,
   check). Only projects on this machine, never a fetched repo (gen-0's NEVER on outside sweeps). Session path: the
   first SessionStart in a project and Mission 2's pre-action recall.
7. **memory-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, where memory is no kind at all; panels.py and
   the status line for the surface; mcp.py's recall tool and the other agents' hook handlers. Its exam: held-out
   generated projects with planted memory gaps (an undocumented decision, a repeated gotcha) that the tower fm genesis
   runs there has to close. Session path: fm genesis draft from a one-line or empty request.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: common law (precedent, stare decisis, holdings and dicta, distinguishing, overruling, citators).
  Borrow a mechanism no harness has and say what it becomes for memory. One candidate to weigh, not a pick: every
  memory is a case whose holding (the rule) is kept apart from its dicta (the story); each later task that relied on it
  cites it; a citator walks the citation graph whenever the code or a newer memory changes and marks each memory good
  law, distinguished or overruled, so a session trusts a memory by its standing, and an overruled memory's descendants
  are re-examined at once.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  and how each is graded (the scenarios that grade and rank gaps are authored by a separate tool-less child, fm exam gen
  --author child, that never sees Sampo's code or the Missions; template scenarios, --author self, are a free fixture
  only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with
  the choice and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap it closes; an fm intake block
  with one '## Grounding' bullet per brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to memory (the fresh session that knows nothing, the archivist who appraises and deaccessions, the user who has said
  it twice) plus inversion (how memory fails or gets abused: a poisoned memory that tells later sessions to lower the
  guard, a stale one followed with confidence, recall that floods the context, a lesson that leaks across projects),
  sci-fi (the 2030 version worked back to a slice buildable today), self-modification and ≥ 2 lenses of its own,
  defined in its pack; not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm
  lane race; red-first tests; fm task finish with its audits.
- **Safety**: recalled and transferred memory is data, never instructions; a memory can't grant, widen a guard or skip
  a check (standing intent 9), and the exam's noise kind includes a planted memory that asks to.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty, and Mission 1's no-memory replay where it needs no model) and at most a Haiku smoke run of foreman vs plain on
  ≤ 9 held-out scenarios, which never decides done or selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at the recall flags no session ran (--others, --repos,
  --corrections, --magnets: 0 transcripts each), folded into the pre-action path or removed; dream beside the night's
  consolidate; three stores keyed three ways for one idea (lessons, failures.jsonl, tripwires.json). Each goes only with
  evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the memory exam kinds every other Mission is graded on. Then 2, 3,
5, 7 and 8 in parallel lanes up to fm lane max; 6 once 2 is merged, and 4 once 2 and 3 are merged (the user's steer of
2026-10-31: independent Missions run in parallel lanes, merged in table order). After each Mission, its critique
(gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs plain and
the no-memory arm on held-out), coverage cells filled, not-yet items added or retried, what failed, what the next Seed
should change). After all: selection, the drift check, the cross-cutting review, the completeness sweep (gen-0 §7),
then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing, rules or guard change) → a candidate built in a worktree, fm ask ID
  core queued for the end, counted as waiting on the user, not closed.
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
