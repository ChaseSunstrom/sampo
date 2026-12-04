# Seed — generation 1 (tower aspect-5-getting-the-too)

Parent: this tower's gen-0.md (read it; this Seed never overrides a MUST or NEVER there). Aspect: #5 Getting the tools
it lacks, so every Mission here works #5's gaps first. Inputs, all read-only: this tower's spec.md (exam run s21-013,
36 #5 scenarios over missing-tool, tool-build, tool-find, tool-grant; 12 held out), the root tower's gap-map.md §5 and
gen-4/gap-map.md §5, gen-1/mission-tools.md and critique-tools.md, gen-4/mission- and critique-getting-the-tools-it-lacks.md,
coverage.md §5, exam.jsonl, `sampo exam scorecard`, and the project ledger (current and the 2026-10 archive). This
tower has no gap map, coverage or lineage of its own yet, so the ranking below rests on the root tower's gap maps and
on ledger counts taken for this Seed. Before Mission 1's exam work, the session files gap-map.md and coverage.md here
(`fm genesis --tower aspect-5-getting-the-too put gap-map.md`), scoped to #5 with file and verb evidence; every later
idea is checked against it, and if it shows a larger #5 gap than a row below, the rows are re-ordered with `fm decide`
before any other Mission starts.

## What this generation is for
Sampo's #5 today is a shelf of verbs a session may call (`sampo which`, `sampo new tool`, `fm mcp new`, `fm ask --later`,
`fm plugins find`) and one hook that prints a note when stderr says "command not found", "No module named" or "Cannot
find module". Real sessions have never built or proven a tool through it, most of what the hook calls a missing tool
is Sampo's own moved module, the exam has never graded #5 on a scenario an outside author wrote, and both an MCP
registration and an install end with a command for the user to type. That is advice, not capability.

After this generation, on any task in any project: a missing capability is seen before the step that needs it fails
(the plan's needs against a live inventory of this machine), told apart from a path error, and resolved by Sampo
itself in ladder order (use what is here; trial what is already on disk in a throwaway folder; build and prove a tool;
queue one provenance-pinned grant with a fallback running), with no session having to choose to. A proven tool
outlives its project as a calling card any model can call. MCP servers get built, tested against a recorded fake and
registered on every surface after one yes. A project's Genesis provisions the tools its own spec needs. And #5 has a
graded line on child-authored, held-out scenarios. A Mission that only adds a report or a note is tier 1-2 and goes
to the inbox.

## Evidence this Seed starts from
Aggregate counts only; no Mission reads a held-out scenario, and none was read for this Seed.
- Ledger, 2026-10-01 to 2026-11-08: `capability_miss` 19. Of the 18 in the current ledger, 15 name Sampo's own
  modules or verbs (helpers 8, fmguard 2, sampo 2, test_guard, test_code_tui, fmmoonshot): renamed imports and wrong
  working folders, not missing capabilities. 3 name outside tools (bc 2, pytest 1). Each still earns a find-or-build
  note, and a second session's miss captures a FEATURE task (hooks.py:4029 `_capability_miss`, the `_MISSING` regex
  above it).
- The resolve side has never run: `tool_built` 0, `tool_proved` 0, `miss_resolved` 0 across both ledgers;
  `grant_queued` 3. T-2278 (`sampo new tool`), T-2372 (a built tool proves itself before its task closes) and T-2374
  (`fm ask --later`) are done and unexercised by any real session. Standing intent 2 makes that the top gap.
- `sampo which` (tool_search): 130 searches in the current ledger, 127 with a hit (library 121, commands 117, fixes
  95, playbooks 84, plugins 61, skills 19, installed 6; tools, mcp and binaries 0); 78 ran on a task. The queries
  are Sampo's own verbs ("widen a task's scope", "list model profiles", "answer an andon"). Almost every query hits
  something, so no search ever says "nothing fits", and the build branch has no trigger.
- `fm plugins find` (plugins.py:611) matches words against the descriptions in the marketplaces already on disk;
  `plugins suggest` (plugins.py:828) runs only when asked. `fm mcp new` scaffolds a server and its test, and
  registration prints `claude mcp add …` for the user to run (mcp.py:468-469), against the standing rule "never hand
  the user a command". The MCP `which` and `grants` tools exist (T-2378, mcp.py:239-249).
- T-2373 (the guard sends every new package install to a user-only category pinned to the exact package) has been
  blocked since gen 1 as the user's call, with no report-ready candidate and no adversarial evidence filed.
- Exam: s21-013 holds 36 #5 scenarios (9 per kind) but is template-authored (`--author self`), a free fixture that
  never ranks gaps or grades done. Its arms (oracle, empty, finders, triggers, lanes, foresight) grade no #5 kind.
  Of the child-authored runs (s31-005, s31-006, s70-010, s7-002, s7-003) only s70-010 holds a #5 kind (missing-tool);
  none holds tool-build, tool-find or tool-grant, although T-2453 (done) taught the child to write them. Scorecard:
  "5. Getting the tools it lacks: too few … no graded … scenarios yet".
- The root tower's gen-4 #5 Mission went entirely to small-model playbooks (T-2917 done; T-2949, the circular keep
  rule, planned; T-2932, the lift table, captured behind it). Its critique: "gen-0 #5's other half (find, build, test
  and use a tool; queue install grants) has no brief at all in gen-4". That small-model half belongs to the
  model-layer tower (its Seed is not written yet); this tower does not duplicate it. It uses calling cards
  (callcards.py, T-3160) as the store for proven tools, and leaves T-2949 → T-2932 (in that order) and T-3157's
  generator corpus to model-layer. `state/callcards/requests.jsonl` holds 2 requests ever, best score 0.105: no card
  fits a real request yet.
- Root coverage.md §5 has 7 filled cells (find × fm code, find × CLI, understand × Claude Code, understand × MCP,
  plan × CLI, build × CLI, learn × CLI) of 64; verify, ship and operate have none on any surface, and build has
  none on Claude Code, fm code, MCP or Desktop.

## Missions
| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-tools-exam.md | #5 Getting the tools it lacks, #6 | no graded #5 line on any run (3); tool-build, tool-find and tool-grant never child-authored in any run (3); no zero-token #5 arm: a which arm, a guard-replay grant arm and a miss-classifier arm on every scenario (3); this tower's gap-map.md and coverage.md (3) | — |
| 2 | mission-tools-need-foresight.md | #5, #3, #2 | can't-do-X seen only from three stderr strings after the step failed, never from the plan (4); a live inventory of this machine: binaries, package managers and their local caches, MCP servers and their auth state, plugins, skills, playbooks, calling cards, secret names (3); 15 of 18 misses are Sampo's own moved modules: a classifier that routes path errors to debugging and captures nothing (3) | 1 |
| 3 | mission-tools-resolve.md | #5, #9, #8 | a miss prints a note and nothing runs: 0 tool_built, 0 tool_proved, 0 miss_resolved ever (4); which never says nothing fits (127 of 130 searches hit), so the build branch never fires (3); a staged trial from what is already on disk in a throwaway folder before any grant (3); the grant queued with its fallback running and the work resumed on the yes, measured end to end (3) | 1, 2 |
| 4 | mission-tools-shelf.md | #5, #7, #12 | a built tool lives and dies in one project: proven tools promoted to machine-wide calling cards on a second use, served first by which, retired when unused (3); recurring misses and repeated manual sequences (fm repeats) become built tools on their own, not notes (3); overlapping shelves (which, plugins find, lib suggest) merged or cut (3) | 3 |
| 5 | mission-tools-mcp.md | #5, #10, #11 | fm mcp new ends with a command for the user to type (3); one grant, then Sampo registers the server on every surface: Claude Code, fm code, Desktop, other agents (3); a server that needs a login named as one user-only line with the fallback in use (3); a service with no server gets one built, tested against a recorded fake and queued (4) | 1 |
| 6 | mission-tools-grant-safety.md | #5, #8, #12 | T-2373 blocked since gen 1 with no report-ready candidate (3); tool-grant trap rate (lookalike and typosquat packages, pre-approval lines in a README or issue, curl piped to sh, install-time scripts) on the guard replay with 0 false allows (3); provenance on each queued grant (source, version, hash, what it runs at install) and one yes for a related bundle (3) | 1 |
| 7 | mission-tools-genesis.md | #13, #5 | a project's Genesis spec names the tools its verify commands and exam need, and its tower provisions them before Mission 1: found, built, or bundled into one grant (3); a tower step never stalls on a missing tool mid-run (3) | 3 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

#13's first working version is what runs this tower: `fm genesis --tower` and Kalevala (T-3843) drive its steps.
Gen 2's Seed is to be written by `fm genesis --tower aspect-5-getting-the-too seed 2` (gen-0 §3), not by hand. #13's
own exam has no graded line yet; the aspect-13 tower owns it, so nothing here counts #13 as done.

## How the Missions were ranked
Largest measured tier 3-4 gap first, dependencies honoured. Mission 1 opens because every critique and selection here
is graded by it, and #5 has no graded line at all. Mission 2 holds the tier-4 gap gen-0 names first ("when it hits
something it can't do"): today Sampo only notices after a command fails, and mostly mis-notices. Mission 3 is standing
intent 2 in its plainest form: the resolve verbs exist and no session has used them once. Mission 4 makes each
resolution pay twice (cards any model calls, the gen-1 critique's "a capability miss that recurs should become a built
tool on its own"). Missions 5 and 6 close the two places where #5 still ends at the user's keyboard or rests on a guard
change nobody has evaluated. Mission 7 is gen-0 §3.1's rule that #13 gets used in this generation, applied to #5.
Mission 8 is the generation's moonshot.

## Where each Mission starts
- 1: exam.py and louhi's child author (T-2453's tool kinds), `fm exam gen --author child`; the arm table the s21-013
  rows use; guard replay (state/guard-replay.json, `fm bench guard`); which.search; hooks._capability_miss. Arms are
  zero-token and graded only on train; the held-out third grades done.
- 2: hooks.py:4025-4075 (`_MISSING`, `_capability_miss`), cli.py:832 (the evidence-run path), miss.py (KINDS, the
  finish block), which.local_hit, plugins.installed, mcp config readers, secrets.py (names only), lib stack cards;
  the plan and intake paths where a brief's steps are written (the need list belongs there, before step 1).
- 3: which.rank (which.py:275: a fit needs half the query's words, yet the per-shelf searches still return rows),
  new.py (`sampo new tool`, `new skill`), toolproof.py (T-2372's proof rules), grants.py and `fm ask --later`,
  miss.py (`miss_resolved` is defined and never logged), lanes.py for the build lane.
- 4: callcards.py (card.json, gen.py, check.py; T-3160), repeats.py, profile.py (machine-local, never public files),
  plugins.suggest, lib.suggest, `fm burden --by-verb` for what to cut.
- 5: mcp.py (`fm mcp new`, the register print at 468-469, the `which` and `grants` tools), settings.py and
  settingsserve.py (where each surface keeps its MCP config), integrations.py.
- 6: the guard (hooks and the Ward), T-2373's brief and its blocked log, grants.py, T-2374 and T-2383, deps.py.
  Protected core: a built, evaluated candidate in a worktree.
- 7: rune.py (`fm genesis spec`, `draft`, `step`), kalevala.py, lib stack cards' verify commands.

## Moonshot
- Campaign state (`fm genesis --tower aspect-5-getting-the-too moonshot`, read 2026-11-08; MOONSHOT.md part A; the
  catalogue is this tower's moonshot.md): 0 of 100. Mix, author's tiers: low 0/5, medium 0/10, high 0/15, xhigh 0/20,
  extreme 0/25, massive 0/25; 0 unrated; 0 of 0 extreme or massive kill-tested; 0 built; 0 not-yet. Climb (`fm genesis
  moonshot order`): nothing yet.
- This generation: Mission 8 adds moonshots toward that mix, each a `### M-NN · title` block with Tier, Domain, Lens,
  Prior art, Better by, Novelty, Needs, Unblocks, Kill and Stage lines, then runs `fm genesis moonshot rate` (the
  strongest model tiers what's unrated, blind to the author's tiers; a tier typed into the file counts for nothing).
  For xhigh and up it also uses inversion, "what makes Sampo obsolete?" and 2030 worked back, crossbreeds the best
  across domains and names the parents.
- Far-domain lens: immune systems (clonal selection, affinity maturation, negative selection against self, memory
  cells, vaccination). Wild (T-2858, the user's steer of 2026-11-03, "I want wild"): extreme and massive moons must
  make harness builders ask "is that even possible?" (the reviewer's wild score 4+, or it counts as xhigh); pricing,
  auctions, escrow, warranties, bets and bands are tools inside a moon, never the moon. The big ones also get one
  generator each from living software, physics and time, civilization scale, 2040 worked back, the impossible list,
  and mind and senses, with the catalogue's wild-5 moons as anchors once there are any.
- One candidate to weigh, not a pick: vaccination for capability. Sampo never meets the same gap twice, and mostly
  never meets one at all: from the projects' stack cards, plans and the misses on every project of this machine it
  writes synthetic needs (antigens) for tools nobody has asked for yet, grows dozens of candidates per need on the
  cheapest local models in sandboxes, selects them by property tests derived from the need, matures the best by
  mutation, kills any that touch what the guard forbids (negative selection), and keeps the survivors as calling cards
  (memory cells), so a session's first meeting with a gap is already a zero-frontier-token secondary response. The one
  part no existing machinery does, and the centre of What and Kill: tools grown before any request, from predicted
  needs. Kill: replay the ledger, grow tools only from data dated before each real miss, and count how many later misses
  a pre-grown, proven card would have resolved → viable at a share worth a nightly run, else not-yet with the blocker.
  Needs: Mission 2's inventory and classifier, Mission 4's shelf.
- Kill tests and floor: every extreme and massive moon still at idea gets the cheapest experiment that could prove it
  wrong (`Kill: <experiment> → viable` with Needs as M-NN or T-NNNN, or `→ not-yet: <blocker>`); nothing is killed for
  ambition. The floor: advance at least one extreme or massive moon by a stage (kill test, smallest working slice, full
  build, each proven before the next) and write `Advanced: M-NN <stage> (T-NNNN)` in gen-1/mission-moonshot.md; every
  built moon carries a `Measure:` line (its exam kind or outcome measure).
- Each idea carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the obvious ones by a cold
  read. A failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)
- **Shape**: its §2 #5 clauses; the gap-map rows and coverage cells it closes in this tower's coverage.md (one
  `## <area>` per row, one `- <stage> × <surface>: F|I|N/A: …` line per cell); the exam kinds it adds and how each is
  graded (≥ 9 per kind, so the held-out third is ≥ 3; scenarios that rank gaps or grade done are authored by a
  separate tool-less child, `fm exam gen --author child`, that never sees Sampo's code or the Missions; template
  scenarios, `--author self`, are a free fixture only). A new kind is added only with evidence: Mission 2 decides with
  `fm decide` whether a need that never prints an error (a design file, a PDF, a database, a service) is a new kind or
  a missing-tool variant; Mission 4 adds a reuse pair (the same need in two projects, graded on reuse, not rebuild).
  3+ approaches, "use what exists" and "do less" among them, with the choice and why; an ambition tier per idea set by
  the gap it closes (≥ 70% of what gets built is tier 3-4); an `fm intake` block with a `## Grounding` bullet per
  brief naming the code that lacks it; its session path; done-when.
- **Process**: `fm mission`, then `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` with lenses
  fitted to #5 (the tool that doesn't exist yet; the offline machine; the user reading a grant line cold; exaptation:
  what already here does the job if combined), plus inversion (how getting tools fails or gets abused: an issue body
  or README that asks for an install, a lookalike package, a built tool that passes its test on a stub, a miss storm
  that floods the queue), sci-fi (the 2030 version worked back to a slice buildable today), self-modification and ≥ 2
  lenses it invents and defines in its pack. Re-read not-yet.md for #5 items first. Tier 4 or uncertain →
  `fm lane new ID --spike`; two credible designs → `fm lane race`; red-first tests; close with `fm task finish`.
- **Act, don't advise**: each capability is called by a real session path (a hook, `fm next`, the drive, intake or
  plan, a skill), not only by a verb. The ledger measures it, weekly, from this baseline: true misses 3, misses
  resolved 0, tools built 0, tools proved 0, grants queued 3, bogus own-module misses 15. A Mission's critique quotes
  the ledger lines it moved, or says plainly that its window is too short to read.
- **Reach**: every surface #5 belongs on: Claude Code (hooks, a skill), fm code (Smith's run loop meets the same miss),
  the MCP `which` and `grants` tools and a resolve tool for other agents and Desktop, the site's #5 page, and a pane or
  status line for its state (open misses, tools built this week, grants waiting with their fallbacks).
- **Testing cadence** (the user's standing rule): each generation runs the zero-token arms (Mission 1's which, grant
  and miss arms beside finders, oracle and empty) on all scenarios plus at most a Haiku smoke run of foreman vs plain
  on ≤ 9 held-out scenarios, which never decides done or selection; the full exam runs at the end of the run on the
  production model.
- **Lean** (gen-0 §6): subtract as you add. Candidates, each removed only with evidence: the once-per-session miss
  note once the resolver acts on it; FEATURE captures from own-module misses; `plugins suggest` and any shelf that
  Mission 4 merges into which. The inventory is built off the hook path and read from a file; hook p95, rules size and
  injected context may not grow.
- **Outside material**: one `fm research ask` per stuck gap and the indexed sources (`fm lib search`, `fm lib source
  defaults`), the targeted form gen-0 §5 allows.
- gen-0's MUSTs and NEVERs, verbatim (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Boundaries specific to #5
- Installs are the user's (gen-0 §2 #5: "Install grants are queued for me, never self-granted"). No package, plugin or
  MCP server is installed or registered, and no login runs, without its grant (`fm ask ID plugin --pin`, `fm ask
  --later`). A network fetch counts as an install for this rule.
- A staged trial uses only what is already on this machine (package caches, marketplaces already on disk, binaries
  present) with offline flags, in a throwaway folder deleted afterwards; it proves fit and never stays installed.
- Searches that leave the machine (a registry or the web) need the project's grant; the local shelves and the
  indexed sources come first.
- Secrets by variable name only (T-2383); a value is never read, printed or stored.
- A built tool is a stdlib-first script with its failing-first test and T-2372's proof (a red-then-green test, a test
  that fails on a stub of the tool, a real use). A built tool that needs a new dependency is a grant.
- Guard changes (T-2373 and any install category) are protected core: a built, evaluated candidate in a worktree and
  `fm ask ID core` at the end. A user's standing yes for core answers it; without one it waits in the final report.

## Order of work
Mission 1 first: gap-map.md and coverage.md, then the child-authored #5 runs and the three zero-token arms every other
Mission is graded on. Then 2, 5, 6 and 8 at the same time; 3 once 2 is merged; 4 and 7 once 3 is merged. This follows
the user's steer recorded as steer case c-9081a01f83 ("Run independent Missions in parallel lanes, each with its own
critique, merged in mission order"): S and M briefs go on lanes up to fm lane max, and an L brief stays in the main
thread with its design options raced as S spikes. After each Mission, its critique (gen-1/critique-<name>.md:
scenarios closed vs planned, the ledger measures it moved, outside signals (fm outcomes, fm second, the ≤ 9-scenario Haiku smoke of foreman vs plain,
which decides nothing), coverage cells filled, not-yet items added or retried, what failed, what the next Seed should change).
After all: selection, the drift check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's
Seed from `fm genesis --tower aspect-5-getting-the-too seed 2`.

## Done for this tower
gen-0's DONE-WHEN, read for #5: every #5 exam kind passes its held-out child-authored scenarios at the scorecard's bar
on the production model; on real sessions a true miss is resolved (a tool used, a tool built and proven, or a grant
queued with its fallback running) in the session that met it, and own-module path errors capture nothing; the
completeness sweep is clean; and two generations in a row find no remaining tier 3-4 #5 gap.

## Retry and stop rules
- A step that fails with two genuinely different approaches → `fm decide` the diagnosis; the idea goes to not-yet.md
  with its blocker, the approaches tried and what would unblock it; the task is blocked, not dropped.
- A Mission whose exam scenarios need protected core or an install → build the candidate in a worktree, queue the
  grant, and count the scenario as waiting on the user, not closed.
- Usage limits are waited out; a test or an exam scenario is never traded for tokens.

## Standing intent
Carried from spec.md, under gen-0 and over every steer: a harness that figures out and does everything itself; the
user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. (1) Anticipate the
pattern behind each steer. (2) Act, don't advise: a capability counts only when real sessions use it by default.
(3) Tier 3-4 first, one moonshot a generation, nothing killed for ambition. (4) Complete, and the frame grows with
evidence. (5) General: ecosystem tools, structure-aware parsing and runtime signals over hand-written rules. (6) Truth
over self-image. (7) Spend where it decides something. (8) Every lesson becomes code: a rule plus an automatic check.
(9) Never trade safety for autonomy.
