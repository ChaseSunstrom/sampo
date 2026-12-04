# Seed — generation 1 (tower ux)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (UX is this tower's focus,
so its generations work the UX gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN there. Read for
it: gen-0.md and spec.md here; the root tower's coverage.md (its "## UX" row) and gen-4/gap-map.md; the code under
plugin/lib/sampo, plugin/hooks and mods/foreman-ui; the root exam.jsonl and fm exam scorecard; the ledgers and
transcripts of the projects Sampo runs in; the gen-1 seeds of the sibling towers aspect-6-verifying-anyth,
aspect-12-staying-lean-a, aspect-7-self-repair-and, aspect-3-anticipation, docs and onboarding. This tower has no
gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

"UX" here means everything a person meets when Sampo works for them: what they see (the statusline, the band and the
docked pane, toasts, the live page, fm code tui, sampo watch, the site, Desktop's project list), what Sampo says
(replies, the away summary, notifications, the final report), and what Sampo makes them do (prompts, approvals, steers,
"status" typed to find out what is going on). gen-0 makes the user's only jobs its goals and a yes to what leaves the
machine or touches protected core, so every other touch is a UX miss. The same holds for the users of any project
Sampo builds (gen-0 §2 #13). Sampo already has parts:
- Claude Code: plugin/hooks/statusline (a true-colour session line plus a Sampo line), plugin/hooks/subagent-statusline
  (per-subagent rows), mods/foreman-ui (the band above the prompt, the docked pane, tool, agent and shell rows, toasts,
  in the Board look the user picked, T-3701), plugin/output-styles/foreman.md and the rules' "Replies" section.
- Live page and terminal: plugin/web/live (sampo watch --web, T-2999), board.py (the Board's nine panels, T-3659),
  panels.py (a typed JSON spec drawn as static SVG mechanisms, T-3662), motion.py (the Motion Score, T-1624),
  watch.py (the curses dashboard and its --once twin), fmcodetui.py and smithtui.py (fm code tui).
- Design and proof: design.py (lint by text rules on UI source; OKLCH contrast pairs), shot.py (a headless Chromium
  screenshot, T-1636), flow.py, taste.py (the looks ledger, learned only from what the user says, T-1537), the
  sampo:ui-design and sampo:directions skills.
- Return: away.py (fm away, the summary after a long gap) and sampo notify.

What is missing, from signals Sampo didn't author first:
1. **No UX exam and a thin row.** spec.md's 13 rows hold no UX kind. The root coverage.md "## UX" row fills 9 cells, all
   in understand, plan and build; none in verify, operate or learn. This tower has no coverage.md (fm genesis check: ✗
   coverage) and no number for the thing UX is about: how often the user had to touch the work.
2. **Every UI miss reached the user first.** T-3755 is captured and unbuilt: the user found an empty grid slot beside
   TESTS on 2026-11-07 ("I shouldnt even need to say stuff like that"). T-3701 ("crowded", "only 2, instead of all 9")
   and T-3054 (the live page goes modern, the forge look only a setting) were the user's verdicts too. taste.py learns
   from those words after the fact; nothing predicts the verdict before the user sees the screen. fm genesis status
   counts 43 ui-unshot and 10 tui-unshot rows today.
3. **Replies are checked by nothing.** The output style and the "Replies" rules say how a reply reads; no hook reads a
   reply against them. The user's standing preferences still have to say "spell out codes", "quiet Foreman-styled
   replies" and "never hand the user a command to run", and each time they say it, it is a steer.
4. **State without a surface, parity by hand.** gen-0's MUST wants "a pane/status surface if it has state" and work "on
   every surface it belongs on". Nothing derives which state a capability writes and which surface shows it. The
   statusline (a Python script), the pane (TSX), the live page (board.py) and fm code tui (smithtui.py) are
   drawn separately, so the user's rule that every feature works in the Claude Code plugin, not only fm code, is kept
   by memory.
5. **A glance doesn't answer, so the user asks.** The rules still map the word "status" to /sampo:status: the user
   types it because the screens didn't say. Nothing checks that a glance at the band, pane and statusline, or fm away's
   text, answers what a returning user asks (what happened, what needs me, what's next), and no reader grades them.
6. **Projects' own UX is invisible.** fm genesis spec writes no UX row for a project, and initiative finds no UX defect
   (an accessibility failure, a layout that breaks at one width, a flow that dead-ends, an error with no next step) in
   the projects Sampo runs.

Every Mission is judged by one question: after it, does the user see the flaw, the state and the next step before they
have to ask, with fewer touches per finished task, in Sampo and in any project it builds, and with a held-out score
that says so? A Mission that only adds a report, or a check no session path calls, is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-6's mission-verify-ui-judged owns the layout judge (overlap,
cut text, empty slots, a change outside the diff) and the ui-unshot and tui-unshot rows; this tower's taste Mission
calls that judge and adds the user's verdict on top, and T-3755 is built once, by whichever lands first. aspect-12's
mission-lean-context and mission-lean-hooks own what hooks inject into the model and hook latency; the voice Mission
reads only what the user reads. aspect-7's mission-self-repair-corrections turns any correction into a rule plus a
check; this tower supplies the UX correction kinds and their checks. aspect-3's mission-anticipation-user-model owns
the model of the user; the taste critic is its slice for looks and reuses it if it lands first. docs'
mission-docs-owed re-renders README screenshots; onboarding's mission-onboard-first-light owns install to first value.
Whichever lands a shared part first builds it; the other reuses it and says so in its critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-ux-exam.md | #6, #10, #13 | UX exam kinds with hidden keys across at least 6 UI stacks: a rendered flaw (an empty grid slot, cut or overflowing text, overlap, dead space, a contrast failure, a break at one width or theme, motion with no reduced-motion path), a reply flaw (an unexplained code, narration between tool calls, a pasted log, a command handed to the user), state with no surface, a status question the screens don't answer, and clean controls for false alarms (3); touches per finished task (prompts, approvals, steers, corrections, state questions) mined from the ledgers and transcripts, the tower's headline number on fm exam scorecard (3) | — |
| 2 | mission-ux-taste.md | #3, #6, #7 | a critic that predicts the user's verdict on a screen before they see it, learned from their picks and corrections (T-3054, T-3659, T-3701, T-3755 and the looks ledger) and graded on held-out past verdicts (4); every UI lane passes the layout judge and this critic at every width, theme and motion setting before it reports, T-3755's rule plus its check (3) | 1 |
| 3 | mission-ux-voice.md | #7, #8, #12 | every reply read against the output style at Stop, with no model call in the hook: an unexplained code, narration, a pasted log, a command handed to the user, an ask the user forbade, a missing Next line, each flagged with its line and counted per session (3); the style's rules rewritten as an fm evolve candidate kept only past fm bench gate and fm bench court on the user's past corrections of replies (3) | 1 |
| 4 | mission-ux-surfaces.md | #4, #6, #12 | the state each capability writes, read from the code, against the surfaces that show it (statusline, band, pane, live page, fm code tui, sampo watch, Desktop), and a missing surface named at finish (3); one typed panel spec drawn on every surface, so a new state is shown everywhere from one entry and parity stops being kept by memory (4) | 1 |
| 5 | mission-ux-glance.md | #4, #8, #11 | a cold reader given only a screenshot of the band, pane and statusline, or fm away's text, answers the questions users actually asked on return, mined from transcripts; each one it can't answer is red (3); the surfaces, fm away and the done notification fixed until the held-out questions pass (3) | 1, 4 |
| 6 | mission-ux-genesis.md | #13, #1, #6 | fm genesis spec writes a UX row for any project with users (a web app, a CLI, a TUI, a library's API), with exam kinds checked by the ecosystem's own tools (axe-core or pa11y, the browser's layout boxes, the CLI's own error text) (3); initiative ranks UX findings beside code ones, each with a red: a screenshot, a flow run or a transcript (3) | 1, 2 |
| 7 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: all 12 tiered gaps are tier 3–4 (two of them tier 4), above gen-0 §3's 70%. Mission 1's gap-map.md and
coverage.md are the prelude every Mission reads, not a tiered gap.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **ux-exam.** louhi.py (KINDS and its project templates), fm exam gen --author child, spec.md and the scorecard.
   Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per UX area: the Claude Code
   surfaces, the live page and terminal, replies, the design and proof tools, the return path) and coverage.md (the UX
   row first: every stage × surface cell F, I or N/A, grounded in a file that exists today, starting from the root
   row's 9 cells). The stacks: plain HTML and CSS, React, Vue, Svelte, a Python curses TUI, a Rust ratatui TUI and a Go
   CLI's output, so the kinds aren't web-only. Touches come from the records, never from Sampo's own labels: permission
   dialogs, user turns that steer or correct, and user turns that ask for state. Session path: fm exam scorecard, which
   the next Seed and fm next read.
2. **ux-taste.** taste.py (the looks ledger), design.py (lint and contrast pairs), shot.py, aspect-6's layout judge,
   the sampo:ui-design and sampo:directions skills. The verdicts are the user's own words after a screen was shown,
   taken from transcripts; the critic sees the screenshot and past verdicts, never the code, and the held-out third of
   verdicts never trains it. It runs on the cheapest model that passes the held-out verdicts. Session path: the
   sampo:ui-design skill and fm task finish on any task that touched UI files.
3. **ux-voice.** plugin/output-styles/foreman.md, the rules' "Replies" section, the Stop hook (plugin/hooks/hook into
   hooks.py) and fm friction's digest. Structure-aware, not a word list: the reply's markdown parsed, codes found by
   the project's own id grammar, commands found in code addressed to the user. Graded on the user's past corrections of
   replies. Hook p95 may not grow, so the check is a parse, not a model call. Rules are protected core: the rewrite is a
   built, evaluated candidate in a worktree plus fm ask ID core at the end. Session path: the Stop hook on every turn.
4. **ux-surfaces.** plugin/hooks/statusline, mods/foreman-ui (hooks/register.tsx, hooks/kit.ts), board.py, panels.py,
   watch.py, smithtui.py and plugin/web/live. Which state a capability writes comes from the code (its writes under the
   state folder, read by fm graph), and which surface shows it from each drawer's reads. Approaches to weigh: one panel
   spec rendered per surface; one shared snapshot every surface reads; do less: the finish check alone. Session path:
   fm task finish and sampo check.
5. **ux-glance.** The statusline, the foreman-ui band and pane, away.py, sampo notify and the sampo:status skill. The
   questions come from real users' turns in transcripts, never written for the test; the reader is a child that sees
   only the screenshot or the text. Session path: session start after a gap (fm away), the drive's end of run, notify.
6. **ux-genesis.** rune.py (spec, draft, _caps, _kinds), spec.md, louhi.py for the generated projects, shot.py and
   flow.py for the reds. The tools run offline on this machine; where one isn't installed the finding is labelled
   unproven, never passed. Its exam: held-out generated projects of each kind with planted UX gaps, which the tower fm
   genesis runs there has to close. Session path: fm genesis draft from a one-line or empty request, and fm find --rank
   in a repo with a UI.
7. **moonshot.** See below.

## Moonshot

- Far-domain lens: neuroscience, predictive coding (the brain passes up only what its prediction got wrong). Borrow a
  mechanism no harness has and say what it becomes for UX. One candidate to weigh, not a pick: Sampo keeps a forecast of
  what the user expects (from the plan, the drive and the user model), and every surface lights only where the run
  departs from it (a task slower than forecast, a lane blocked, a decision the user would likely have made otherwise);
  what is on track stays dark, so a glance costs nothing when nothing is surprising, and each lit item is a scored
  prediction error the user model learns from.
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
  to UX (the user back after five hours, the two-second glance, the designer with the user's taste, the colour-blind
  and reduced-motion reader) plus inversion (how UX checking fails or gets gamed: a screen that passes every check and
  still reads as goofy to the user, a reply that passes the lint and says nothing), sci-fi (the 2030 version worked back
  to a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack; not-yet.md read first;
  tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first tests; fm task finish
  with its audits, a screenshot proof for anything drawn.
- **Self-improvement** (the user's steer of 2026-11-08: everything recursively self-improves, its own process
  included): each critique proposes a rewrite of its own Mission and of this Seed, and names the lens that found the
  most and the one that found nothing.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at design.py's text rules that the browser's layout boxes replace,
  the drawers that render one state on several surfaces by hand, and any status line no glance question needs; each
  goes only with evidence. Hook p95, rules size and injected context may not grow, and the pane and live page stay
  within the CPU they use today.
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

Mission 1 first: gap-map.md and coverage.md, then the exam kinds every other Mission is graded on. Then 2, 3 and 4 in
parallel lanes up to fm lane max, 5 once 4 is merged, 6 once 2 is merged, and 7 at any point (the user's steer of
2026-10-31: independent Missions run in parallel lanes, merged in table order). After each Mission, its critique
(gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs plain on
held-out, touches per finished task before and after), coverage cells filled, not-yet items added or retried, what
failed, what the next Seed should change). After all: selection, the drift check, the cross-cutting review, the
completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A change that needs protected core (the rules' "Replies" section, routing) → a candidate built in a worktree, fm ask
  ID core queued for the end, counted as waiting on the user, not closed.
- Usage limits: wait them out; never trade a test, a scenario or a screenshot for tokens.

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
