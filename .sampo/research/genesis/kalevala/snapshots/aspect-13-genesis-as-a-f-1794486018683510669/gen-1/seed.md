# Seed — generation 1 (tower aspect-13-genesis-as-a-f)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (13. Genesis as a feature
is this tower's focus, so its generations work #13's gaps first). This Seed never overrides a goal, MUST, NEVER or
DONE-WHEN there. Read for it: gen-0.md and spec.md here; the root tower's gen-4/gap-map.md §13, coverage.md row 13,
lineage.md and gen-1/critique-genesis.md; the code under plugin/lib/sampo (rune.py, kalevala.py, scout.py, louhi.py,
mcp.py); the root exam.jsonl; the ledgers of the 15 projects Sampo runs in; the two sibling seeds filed so far
(aspect-1-initiative and aspect-10-beyond-code, gen-1). This tower has no gap-map.md, coverage.md, not-yet.md or exam
line yet (sampo genesis check: ✗ coverage).

## What this generation is for

#13 asks for the whole tower as something Sampo ships and runs by itself, in any project, so nobody hand-writes a
prompt like gen-0 again. Most parts exist:
- One entry point: `sampo genesis` (rune.py: draft, init, spec, step, put, seed, select, drift, sweep, review, exam,
  export, live) and the sampo:genesis skill (plugin/skills/genesis/SKILL.md), driven stage by stage by `genesis step`.
- A self-written gen-0: rune.draft writes one from a line or nothing, from templates/genesis.md, the project's README
  and languages (rune.facts), the user's corrections and open briefs' quoted MUST/NEVER lines, with a Sonnet child
  naming the §2 capabilities (rune._child_caps) or rune.FALLBACK when no model runs.
- Starting by itself: scout.probe_genesis offers a tower once when a project with 10+ done tasks drains its queue;
  under full autonomy with the user's own standing goal it starts one (scout._auto_start, T-2178).
- A spec and exam of its own: rune.spec turns §2 into held-out scenarios; rune.exam grades drafts (G-line, G-none,
  G-sweep; arms genesis, plain, oracle, empty); louhi.SESSIONS has a "genesis" session arm (G-tower, T-2112).
- Many towers at once: Kalevala (kalevala.py, T-3050, T-3053, T-3841, T-3843) opened 26 towers from the root gen-0
  plus one aspect each, and now runs the steps no job runs as headless sessions; this seed is one of them.
- Surfaces: the Genesis site page (fm genesis export and live), MCP genesis_status (mcp.py:96), the tower's next
  action in the statusline, fm code's TUI (smithtui.py:1764) and the Desktop feed (watch.py:693).

What is missing, from signals Sampo didn't author first:
1. **It has never started anywhere but here.** 0 genesis events in the other 14 project ledgers. jarvis-code's briefs
   hold "Super improve jarvis code, keep adding features" (T-0041) and then rounds 2 and 3 run by hand as brainstorms
   (T-0058, T-0068): a Genesis tower done manually. nixie holds "super improve nixie". None started a tower; no
   project's meta holds the scout's genesis:start key, so the one-time offer never fired. rules/foreman.md:13 still
   sends "super improve it" to /sampo:brainstorm. (Standing intent 2: a capability no session calls is a top gap.)
2. **#13 has no exam in this tower.** spec.md here ends "No exam kind yet … Genesis as a feature": rune.spec maps §2
   only to louhi.KINDS, and the draft exam's kinds (rune.GEN_KINDS: line, none, sweep) and G-tower aren't among them.
   aspect-1's seed says #13's exam is this tower's to own, so no tower can count #13 done until this one grades it.
3. **The draft score measures shape.** exam.jsonl genesis-s0: genesis 9/9 held out, plain 0/9 (14–17 misses each),
   but the root critique says the gap is "partly by construction": templates/genesis.md already carries the MUST/NEVER
   lines and section titles rune.cover grades, and plain never sees them; on what each arm was given they tie 9/9.
   Standing intent 6: a check that measures format instead of substance is a bug.
4. **The tower half of the exam failed and never re-ran.** G-tower on s0-001: genesis found 3/3, fixed 0/3, 13 false
   alarms; plain fixed 3/3 with 9. The cause (a table-less seed read as a dry generation) was fixed by T-2119; no
   G-tower line exists since. A whole tower closing planted gaps in a fresh project is #13's real test.
5. **The feature doesn't write its own seeds.** gen-0 #13: "From generation 2 on, this run's own Seed is written by
   the feature". The ledger has one genesis_seed event (gen 3, 2026-11-02); the gen-2 and gen-4 seeds were each filed
   by five hand puts. Kalevala runs `genesis seed N` as a job from gen 2 (kalevala.JOB_VERBS), so 26 towers will
   file rune._seed's output as it stands; whether that output survives the cold read, drift and selection unedited
   has never been measured.
6. **A spec of its own is code-shaped.** _child_caps keeps only louhi.KINDS (code defects), and the hooks' path
   (_auto_start, model=False) always gets FALLBACK's nine code-repo capabilities, whatever the project is (firmware,
   a print model, a trading bot, a music app are among the user's).
7. **Nothing carries over.** templates/genesis.md last changed for renames (T-2879, T-2818) and the standing intent
   (T-2191). Four root generations of lineage, the lenses' yields and 26 towers' seeds feed no draft.
8. **Kalevala is Foreman-only and loose.** kalevala.aspects reads Foreman's coverage.md areas; spec failed 28 times
   across the 26 towers before T-3841's shared run and the seed was skipped 24 times before T-3843's sessions; its
   session prompt points at research/genesis/towers/NAME/, which doesn't resolve from the session's worktree (the
   tower lives under the state folder: `sampo genesis --tower NAME status` prints it). Towers don't see each other's
   Missions: aspect-10's Mission 7 (mission-beyond-genesis.md) and this seed's Mission 4 touch the same draft code.

Every Mission is judged by one question: after it, given only "make this great", "super improve this" or nothing, in
a project it has never seen, does Sampo start a tower by itself, write a gen-0 and §2 that fit that project, run the
tower to closed planted gaps with few false alarms, and write its own next seed, with a held-out score that says so?
A Mission that only adds a report, or a verb no session path calls, is tier 1–2 and goes to the inbox.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection here is graded by it; ≤ 8
Missions, one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-genesis-exam.md | #13, #6 | #13 graded in spec.md, the scorecard and Kalevala's select (3); the draft scored on substance, the template's own lines counting for neither arm (3); G-tower re-run on child-authored held-out projects, sized to finish a generation (3) | — |
| 2 | mission-genesis-self-host.md | #13, #7 | gen-N/seed.md written by `sampo genesis seed N` and filed with no hand edit, measured by edit distance on replayed root generations (4); every hand revision after a seed job logged as a diff and turned into a _seed test (3) | 1 |
| 3 | mission-genesis-route.md | #13, #11, #2 | a sweeping request or a dry queue starts a tower in any project by itself, read from the request's structure, not a word list (3); why the scout's offer never fired, fixed (3); the routing line as a core candidate (3) | 1 |
| 4 | mission-genesis-spec.md | #13, #10, #2 | the project's kind from ecosystem signals and a §2 for that kind, exam kinds grown with evidence (4); a $0 local draft on the hooks path instead of FALLBACK (3); graded on the user's own projects' later history (3) | 1 |
| 5 | mission-genesis-carry.md | #13, #7 | a carried-defaults layer: winning seed sections, mission template and lenses by yield, each citing the exam delta that kept it, read by draft and seed (3) | 1, 2 |
| 6 | mission-genesis-anywhere.md | #13, #9 | one tower from draft to gen-1 select, headless, in a throwaway copy of any project, recovering stopped steps (4); MCP draft, step and put with --tower; a tower panel on Desktop and fm code (3) | 1, 3 |
| 7 | mission-genesis-many.md | #13, #9, #12 | a cross-tower claim map so nothing is built twice across 26 towers (3); spend per tower by scenarios closed, a tower dry two generations retired (3); session prompt and paths that resolve (3) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **genesis-exam.** rune.spec, rune._kinds, rune.GEN_KINDS, rune.exam and rune.cover; louhi.SESSIONS and its GENESIS
   prompt; kalevala._tower_scores. Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass
   per #13 bullet: entry point, starts by itself, spec of its own, carries over, exam) and coverage.md (row 13 first:
   8 stages × 8 surfaces, each cell F, I or N/A, grounded in a file that exists today; the root row 13 fills 11 and
   still cites plugin/lib/fmgenesis.py, a shim). The substance score: a hidden key per generated project lists its
   planted gaps and the user's planted MUST/NEVER lines (rune.PLANT); a draft passes when it carries the planted
   lines verbatim and its §2 names a capability whose exam kinds catch each planted gap, with no capability the
   project can't have; lines both arms could copy from the template score for neither. Scenarios that grade are
   authored by fm exam gen --author child. G-tower runs one held-out project per kind (line, none, sweep) and grades
   gaps closed, false alarms and false dones. Session path: sampo exam scorecard and the next seed, which read it.
2. **genesis-self-host.** rune.seed and rune._seed (from the kept ancestor's seed and the critiques), kalevala.JOB_VERBS
   and SESSION_MODELS. Replay the root's gens 2–4 and the siblings' gen-2: run seed N against what was filed, and
   fix rune._seed until its output passes put's cold read, drift and step unedited. Each hand revision a session
   still makes after a seed job is logged as a diff and becomes a test case for _seed. Session path: Kalevala's
   round, where `sampo genesis step` names `seed N` and kalevala.job_argv runs it.
3. **genesis-route.** scout.probe_genesis and _auto_start, mandate.get, the drive (fm next, the Stop hook) and intake
   (sampo intake, sampo task new). A sweeping request is read from its structure: no criterion, no file or symbol
   named, whole-project scope, rounds asked for (jarvis-code T-0041 → T-0058 → T-0068 is the replay case), never a
   phrase list (standing intent 5). Under full autonomy the drive drafts and inits gen-0 on a branch and starts the
   tower; otherwise one offer. The routing change to rules/foreman.md is protected core: a candidate in a worktree
   and `fm ask ID core` at the end. Exam kind route: a sweeping request starts a tower (genesis_init in the ledger);
   an S request and a sensitive project never do. Session path: intake and the drive.
4. **genesis-spec.** rune.draft, rune._child_caps, rune.FALLBACK, rune.facts and rune.grow. The kind comes from the
   repo's manifests, file types, build tool, CI and validators, as infra.py picks a validator; a kind with no exam
   kind yet grows one through fm genesis grow with its evidence. The hooks' path drafts with a local model at $0
   (moonscale, as `sampo ideas --model local` does), FALLBACK only when no model answers. Grade: a backtest on the
   user's own projects, read-only and skipping any marked sensitive: draft a §2 from each project as it stood at an
   old commit, and score it against the briefs and corrections the user filed after that commit (the hidden key the
   user wrote, not Sampo). Before its briefs it reads aspect-10's mission-beyond-genesis.md and its tasks: non-code
   project families stay there, the kind detector and the backtest grade are here, and both claim through Mission
   7's map. Session path: sampo genesis draft, which Mission 3's route calls.
5. **genesis-carry.** templates/genesis.md, lineage.md, rune.select and rune.frontier, the ideas lens records, and
   kalevala.registry. A carried line names the generation and tower it came from and the exam delta that kept it; a
   reverted rewrite never carries; changes to the template go through fm evolve and stay only past fm bench gate
   (gen-0 §6). Session path: rune.draft and rune._seed read the carried layer on every call.
6. **genesis-anywhere.** kalevala.step, session_argv and _held_why; louhi's genesis session arm; mcp.py (genesis_status
   only today); smithtui.py and watch.py, which show the root tower only. A tower runs in a throwaway copy, never in
   the user's checkout; anything that leaves the machine is a grant in the final report. Exam: G-tower in at least 6
   languages. Session path: Kalevala's round, MCP clients, Desktop, fm code.
7. **genesis-many.** kalevala.start, aspects, gen, select and registry; rune.check's gap-map rule. Before any tower's
   briefs, each Mission's gaps are checked against every other tower's seeds, Missions and open tasks; an overlap is
   merged, deferred with a link, or split by a named boundary. The manifest carries cost and scenarios closed per
   tower step, so Kalevala's share goes where towers close scenarios (standing intent 7). The session prompt names
   the tower's real home. Lean: the cost of 26 towers' reads, puts and cold reads multiplied out per day. Session
   path: Kalevala's round and fm genesis check.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: developmental biology. An embryo grows many cell types from one genome by reading gradients, commits
  cells to fates, and removes the ones that don't fit. Borrow a mechanism no harness has and say what it becomes for a
  harness that seeds itself. One candidate to weigh, not a pick: towers stop being a fixed aspect list; each reads a
  shared field (open coverage cells, the other towers' claims, exam deltas) to choose its focus, a tower dry for two
  generations dissolves and returns its share, and a germline tower whose only subject is the gen-0 template is bred
  across projects, so what Genesis is grows by heredity and selection.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2 (#13's five bullets first); the gap-map rows and coverage cells it
  closes; the exam kinds it adds and how each is graded (scenarios that grade come from fm exam gen --author child, a
  tool-less child that never sees Sampo's code or the Missions; --author self templates are a free fixture only; ≥ 9
  per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with the choice
  and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap it closes; an fm intake block with one
  '## Grounding' bullet per brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to its area plus inversion (how a self-starting, self-seeding harness fails or gets abused: a tower started on the
  wrong goal, a seed that drifts by small hand edits, a carried default that locks in a loss), sci-fi (the 2030 version
  worked back to a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack;
  not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first
  tests; fm task finish with its audits.
- **Testing cadence** (the user's steer of 2026-11-01): each generation runs the zero-token arms (oracle, empty, the
  draft exam's free arms) and at most a Haiku smoke run of genesis vs plain on ≤ 9 held-out scenarios, which never
  decides done or selection; the full exam and the long-horizon tier wait for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at what Kalevala's sessions make redundant (hand-seed steps in
  the sampo:genesis skill text), fixtures the substance score replaces, and draft paths no session calls; each goes
  only with evidence. Hook p95, rules size and injected context may not grow; 26 towers multiply every per-step cost.
- **Outside material**: one fm research ask per stuck gap and the indexed sources (fm lib search), the targeted form
  gen-0 §5 allows. The user's own projects are their history (gen-0 §4), read in place or in a throwaway copy.
- **gen-0's MUSTs and NEVERs, verbatim** (a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Order of work

Mission 1 first: gap-map.md and coverage.md, then #13's exam, which every other Mission and Kalevala's selection are
graded on. Then 2, 3, 4 and 7 in parallel lanes up to fm lane max (the user's steer of 2026-10-31: independent
Missions run in parallel lanes, merged in table order), 5 once 2 is merged, 6 once 3 is merged; 8 at any point.
After each Mission, its critique (gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes,
fm second, genesis vs plain on held-out), coverage cells filled, not-yet items added or retried, what failed, what the
next Seed should change). After all: selection, the drift check, the cross-cutting review, the completeness sweep
(gen-0 §7), then gen 2's Seed, written by `sampo genesis --tower aspect-13-genesis-as-a-f seed 2`, not by hand:
that is Mission 2's own test.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (the routing line, a guard rule) → a candidate built in a worktree, fm ask ID
  core queued for the end, counted as waiting on the user, not closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens.

## Done for this tower

gen-0's DONE-WHEN, read for #13: given only "make this great", "super improve this" or nothing, on held-out generated
projects, the self-written gen-0 covers every MUST, NEVER and section of the hand-written one on substance, not
template text; the tower it runs closes the planted gaps; a project other than Foreman starts its own tower; and this
tower's gen-2 seed is the feature's own output, filed unedited. Then the completeness sweep is clean, and two
generations in a row find no remaining tier 3–4 gap.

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
