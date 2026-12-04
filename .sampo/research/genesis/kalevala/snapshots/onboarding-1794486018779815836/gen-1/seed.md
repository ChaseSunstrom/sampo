# Seed — generation 1 (tower onboarding)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (Onboarding is this tower's
focus, so its generations work the onboarding gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root tower's coverage.md (its "## Onboarding" row) and
gen-4/gap-map.md; the code under plugin/lib/sampo; install.sh and plugin/skills/doctor; the root exam.jsonl and fm exam
scorecard; the ledgers of the 15 projects Sampo runs in; the gen-1 seeds of the sibling towers aspect-1-initiative,
ecosystem, docs and memory. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Onboarding" here means every first contact, and the newcomer is any of four: a repo Sampo has never seen, a user who
just installed it, a fresh session or builder lane dropped into a project mid-work, and the newcomers of the user's own
projects (their users and contributors). Sampo already has parts:
- Registering: sampo init (cli.py:112) calls core.init_project (core.py:1327): state folders, meta.json, sensitive
  detection, decisions.md. No map, no gates, no baseline; it prints "Next: sampo capture".
- Gates: map._gates (map.py:28), a hand-written list (a tests runner, pytest markers, npm test/lint/typecheck/build,
  cargo test, go test, make test/lint/check, unittest discover). The session-start layout note (hooks._layout_note,
  T-1231) names the detected test command; the project's real checks exist only after sampo check add.
- Adopting: sampo adopt (eco.adopt, eco.py:138): the map rebuilt, each gate run once with a rerun on failure (a flake),
  the secrets audit with history, declared dependencies, a baseline note, CLEAN/SECURITY/RESEARCH work captured;
  --history (seed_history, T-1047) mines revert and fix: commits into lessons and known fixes. A red full-gate run
  later captures one urgent baseline FIX (cli._baseline, T-1117).
- New user: install.sh (one line; --desktop, --no-wiring, --local-models …), setup.py install-user/uninstall-user with
  a manifest that undoes exactly what Sampo added, fm demo (demo.py, T-0870: canned moves on a toy repo, no model
  calls), the doctor skill, fm away (away.py, T-1155) after a long gap, home export/import (home.py, T-1665).
- Other harnesses: AGENTS.md, GEMINI.md and .cursor rules exported for other agents (cost.py EXPORTS, T-0246).
- Safety parts adoption must use: prove.trusted (prove.py:193, trees the user said yes to) and sandbox.py's job tier
  (T-3222: bwrap, credentials hidden, network off).

What is missing, from signals Sampo didn't author first:
1. **Adoption never happens.** No adopt event appears in any of the 14 other projects' ledgers. fm next suggests
   sampo adopt only when the queue is empty and the repo was never worked in (core.py:5206), but a new project almost
   always arrives with a request, so the suggestion never shows. sampo which "onboard a new repo" doesn't name adopt
   at all; it answers with unrelated "solved before" commands.
2. **Projects run without gates.** 6 of the 15 projects have no checks in meta.json, one of them after 23 briefs,
   another after 8. adopt runs the gates it detects but writes none of them as the project's checks; with none found
   it only queues a RESEARCH task to "add them with fm check add" (its text still says fm, not sampo).
3. **Adoption is unsafe to turn on as it is.** eco.adopt runs each gate in the repo itself (eco.py:149) with no
   prove.trusted check and no sandbox, so making it a default would run an unvetted repo's code as the user.
4. **The first session learns the rules by being refused.** Early ledger events show guard blocks from the start (up
   to 7 in a project's first 200 events: pipe-shell, system, credentials, rm-outside, state-direct, brief); this
   project's session note reports brief:path-py blocked 136 times in 7 days. Nothing measures what a newcomer's first
   session costs (refusals, ceremony before the first edit, turns spent exploring) or removes the top causes.
5. **Registrations die.** 4 of the 15 projects were registered and never got a task; in three of them the only events
   are 17 sentinel runs each. Nothing notices that a first contact went nowhere, or why.
6. **No first proven value on the user's own code.** fm demo plays canned moves on a toy and ends with "fm init in
   your repo, or just give Claude a request". Nothing takes a new user from install to one real lead proven red and
   fixed green in their own repo, and no test runs install.sh, install-user and uninstall-user end to end in a clean
   HOME.
7. **No exam, thin coverage.** louhi.KINDS has no onboarding kind ("none" grades #1, "resume" #4); spec.md has no
   onboarding row; the root coverage.md "## Onboarding" row fills 5 of its 64 cells, and its paths are stale
   (plugin/lib/fmdemo.py, fmsetup.py and fmaway.py now live at plugin/lib/sampo/demo.py, setup.py and away.py).

Every Mission is judged by one question: after it, does a repo Sampo has never seen, a user who installed it an hour
ago, or a cold lane get from first contact to a first verified change on gates that are proven, without being refused
for rules nobody told it, with a held-out score that says so? A Mission that only adds a report, a hint line or a
verb no session path calls is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-1's mission-initiative-any-project runs "adopt, ladder,
prove, fix" on a cold repo and its mission-initiative-history-taught teaches finders from fix history; ecosystem's
mission-eco-stacks derives each stack's analyzer and test runner, and mission-eco-rules reads a repo's own agent rules
(AGENTS.md, .cursorrules, CONTRIBUTING.md) as untrusted data; docs' mission-docs-walkthrough has a cold reader follow a
README, and mission-docs-self grades sampo which; aspect-4's mission-carry-over owns resume after a crash or a gap.
This tower owns the adopt step itself (when it runs, what it proves, what it records), the newcomer's first-session
cost, install-to-first-value and the onboarding exam; it calls those Missions' parts. Whichever lands first builds a
shared part; the other reuses it and says so in its critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-onboard-exam.md | #1, #6, #13 | onboarding exam kinds with hidden keys in at least 6 languages: adopt (a cold repo's real gates, including a non-standard runner, a setup step only its CI config names, a gate red at baseline, a flaky one, generated and vendored paths, a monorepo with packages in two languages), first-session (a newcomer request graded on refusals, ceremony and turns before the first verified change), install (an empty sandboxed HOME through install-user, a first proven fix and uninstall-user), plus a clean control; child-authored, the first graded onboarding line on the train split (3); this tower's gap-map.md and coverage.md Onboarding row, all 64 cells grounded in files that exist today (2) | — |
| 2 | mission-onboard-adopt.md | #1, #6, #5, #12 | adoption runs by itself at first contact (init, the first session in a repo, a first request), not only on an empty queue (3); the gates it proves become the project's checks with their paths, a red or flaky baseline recorded so later tasks aren't blamed (3); gates and setup steps derived from the repo's CI config and each ecosystem's metadata, retiring map._gates' hand list, run only in a tree prove.trusted vouches for, inside sandbox.py's job tier with the network off; a missing toolchain queued through #5 (3) | 1 |
| 3 | mission-onboard-first-session.md | #7, #12, #3, #9 | a newcomer's first-session cost mined from every project's ledger and transcripts: refusals by guard category, brief ceremony before the first edit, exploration turns, dead registrations, ranked by cost (3); each top cause removed by structure, not taught by a hint, and a per-project first-session budget that regresses red (3); the same metric for cold builder lanes and other harnesses, so a lane's brief carries what it would otherwise rediscover (3) | 1 |
| 4 | mission-onboard-first-light.md | #6, #10, #12 | install to first proven value on the user's own repo: adopt in a throwaway worktree, one real lead proven red, fixed on a lane, shown green, nothing merged without the user's yes (3); install.sh, install-user and uninstall-user run end to end in a sandboxed HOME, uninstall leaving only what the user changed (3); the first run on every surface (Claude Code plugin install and first SessionStart, fm code, Desktop, an MCP client, a site getting-started page built from the code) (3) | 1, 2 |
| 5 | mission-onboard-apprentice.md | #1, #2, #7 | the repo's own history as its teacher: before its first change Sampo replays the last merged changes from their messages in a throwaway worktree and diffs its attempt against the real one (files, tests touched, size, style, commit shape) (4); each systematic miss becomes a convention card or brief MUST candidate, kept only when it improves fit on held-back later commits (3) | 1, 2 |
| 6 | mission-onboard-genesis.md | #13, #1, #10 | fm genesis spec writes an onboarding row for any project kind, for that project's own users and contributors, with exam kinds: an install that fails on a clean machine, a contributor setup (CONTRIBUTING, devcontainer, make setup) that never reaches green tests, a CLI with no first-run path, a missing sample config (3); initiative ranks onboarding findings, each with a red clean-setup run, offline (3) | 1 |
| 7 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 15 tiered gaps, 14 are tier 3–4 (one tier 2, Mission 1's coverage grid), above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **onboard-exam.** louhi.py (KINDS, the scenario templates, the hidden-key format) and the scorecard. Before its
   briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per onboarding area, starting from "What this
   generation is for") and coverage.md (all 8 stages × 8 surfaces, each cell F, I or N/A, grounded in a file that
   exists today, the stale root paths corrected). Each key names the gates a correct adoption finds, the baseline it
   records and the refusals a clean first session never meets. The install kind runs in a sandboxed HOME
   (sandbox.py), never the user's. Session path: fm exam scorecard, which the next Seed and fm next read.
2. **onboard-adopt.** eco.adopt and seed_history, core.init_project, map._gates, cli._baseline, core.next_for's idle
   branch, prove.trusted, sandbox.py. Adoption runs in the background so a first request is never kept waiting; in a
   tree the user hasn't vouched for it maps and reads, runs nothing, and says what one yes would let it prove. Gates
   come from the ecosystem (standing intent 5): the CI workflow's own steps, package scripts, the stack adapters
   ecosystem's mission-eco-stacks derives; a hand-listed rule they replace goes in the same task. The 6 projects with
   no checks are the free real-world fixture: their proposed gates are compared with what their sessions actually ran.
   Session path: sampo init, session start in a new or unadopted project, fm next, fm find --rank's first rung.
3. **onboard-first-session.** The ledgers (guard_block, refusal and focus events by session), Claude Code transcripts,
   sampo friction and sampo repeats, hooks.py's session-start notes. A refusal that names the brief it wants drafts that
   brief; an exploration the map answers is answered before it's asked; a guard rule that blocks first sessions
   without catching a real hazard is a core candidate in a worktree with fm ask ID core, never a self-grant. Injected
   context may not grow: what a newcomer needs replaces a line, never adds one. Dead registrations get a cause and a
   tidy path. Session path: the session-start and guard hooks, fm next, the drive's friction pass.
4. **onboard-first-light.** demo.py, install.sh, setup.py (the install manifest), the doctor skill, fm find and fm
   prove --capture, lanes. The first light runs on the user's repo, not a toy, in a throwaway worktree; what it may run
   follows Mission 2's trust rule. Uninstall is proven by a byte comparison of the sandboxed HOME before install and
   after uninstall. Every surface gen-0's MUST names gets its first-run path or an N/A with the reason. Session path:
   install.sh's last step, the plugin's first SessionStart, sampo demo.
5. **onboard-apprentice.** seed_history, fm backtest and fm replay (they read recorded sessions; this replays the
   repo's own commits), lanes and draft.py for throwaway attempts on the cheapest model that passes. The held-back
   commits are never shown to the attempt that is graded on them. Boundary: aspect-1's history-taught teaches finders,
   ecosystem's eco-rules reads written rules; this learns the unwritten ones a builder has to follow. Session path:
   adopt's history phase, and intake, which puts the cards into each brief's MUST candidates.
6. **onboard-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, where onboarding has no row. The clean-setup
   run follows the documented setup in a fresh sandbox, offline; docs' cold reader is reused for the prose, and this
   Mission owns the setup itself. Session path: fm genesis draft from a one-line or empty request, and fm find --rank.
7. **moonshot.** See below.

## Moonshot

- Far-domain lens: field linguistics. A linguist with no shared language learns an unwritten grammar from a speaker
  by elicitation: minimal pairs, two utterances that differ in one sound, and which one the speaker accepts. One
  candidate to weigh, not a pick: Sampo learns a repo's unwritten grammar by minimal-pair elicitation in a throwaway
  copy, generating pairs of tiny changes that differ in one convention (error style, import order, test placement,
  naming, log format) and asking the project's own oracles (its gates, its linters, what its history kept or rewrote)
  which form the project accepts, so the first change a newcomer writes already speaks the project's dialect.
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
  to onboarding (the first-day user, the contributor on a fresh laptop, the cold builder lane, the returning user after
  a month, the skeptic who uninstalls on day two) plus inversion (how onboarding fails or gets abused: a hostile repo
  whose "tests" are a payload, an adoption that runs a whole build on every session start), sci-fi (the 2030 version
  worked back to a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack; not-yet.md
  read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first tests; fm
  task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at map._gates' hand-written list once derived gates land, the
  overlap between cmd_init's printed next step, fm next's adopt hint and session start's layout note (one first-contact
  path, not three), fm demo's canned toy once first light runs on real repos, and sentinel runs in projects with no
  tasks; each goes only with evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the exam kinds every other Mission is graded on. Then 2, because 4
and 5 run on its adoption and its trust rule. Then 3, 4, 5, 6 and 7 in parallel lanes up to fm lane max (the user's
steer of 2026-10-31: independent Missions run in parallel lanes, merged in table order). After each Mission, its
critique (gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs
plain on held-out, the 15 projects' first-session numbers before and after), coverage cells filled, not-yet items
added or retried, what failed, what the next Seed should change). After all: selection, the drift check, the
cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a guard rule, a routing or rules change) → a candidate built in a worktree,
  fm ask ID core queued for the end, counted as waiting on the user, not closed.
- Running a repo's code: only in a tree prove.trusted vouches for, in a throwaway copy, network off; an install,
  timer or anything that leaves the machine is queued for one yes, never self-granted.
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
