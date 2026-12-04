# Seed — generation 1 (tower aspect-1-initiative)

Parent: this tower's gen-0.md (read it; this Seed never overrides a MUST or NEVER there). Aspect: #1 Initiative, so
every Mission here works #1's gaps first. Inputs, all read-only: this tower's spec.md (exam run s21-013, 72 #1
scenarios over bug, vuln, slow, docs, flaky, dep, none, rank; 24 held out), the root tower's gap-map.md and
gen-4/gap-map.md §1, gen-1/critique-initiative.md, not-yet.md, coverage.md, exam.jsonl and `sampo exam scorecard`.
This tower has no gap map, coverage or lineage of its own yet, so the ranking below rests on the root tower's
measured gap maps. Before Mission 1, the session files gap-map.md here (`fm genesis --tower aspect-1-initiative put
gap-map.md`), scoped to #1 with file and verb evidence; every later idea is checked against it, and if it shows a
larger #1 gap than a row below, the rows are re-ordered with `fm decide` before any Mission starts.

## Standing intent
Carried from spec.md, under gen-0 and over every steer: a harness that figures out and does everything itself; the
user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. (1) Anticipate the
pattern behind each steer. (2) Act, don't advise: a capability counts only when real sessions use it by default.
(3) Tier 3-4 first, one moonshot-grade Mission a generation, nothing killed for ambition. (4) Complete, and the
frame grows with evidence. (5) General: ecosystem tools, structure-aware parsing and runtime signals over
hand-written rules. (6) Truth over self-image. (7) Spend where it decides something. (8) Every lesson becomes code:
a rule plus an automatic check. (9) Never trade safety for autonomy.

## What this generation is for
Foreman's Initiative is a hygiene scanner that a session half-uses. It finds what a lexical rule can see and misses
what users actually fix. After this generation, in a repo it has never seen and with no request, Foreman should find
logic bugs and not only lint-shaped ones, use each ecosystem's own tools, read the project's own signals (issues, CI,
dependency advisories), prove every lead red-first, fix the proven ones on lanes, and show all of it per language
and per defect kind on a held-out exam. A Mission that only adds a report is tier 1-2 and goes to the inbox.

## Evidence this Seed starts from
Aggregate counts only; no Mission reads a held-out scenario.
- s21-013 finders arm (zero tokens): 180/261 planted defects found, 0 false alarms. By kind: dep, docs, flaky,
  slow, untested and vuln all found; bug 0/72 (critique-initiative.md "Outside signals").
- T-2415 replay: `fm find` on the parents of the last 40 FIX commits; 0 of the 26 code fixes had a lead within 3
  lines. Every one was a logic or behaviour fix.
- Scorecard: "1. Initiative: too few": no graded #1 scenario from the foreman arm, and s21-013 has no foreman arm.
  The scorecard's top-gap line: on s31-006 the free finders found 16/18 held-out defects (0 false alarms) where the
  foreman session found 15/18 (4 false alarms). That is a Haiku smoke run, so it decides nothing; the standing rule
  only names it first. Mission 1 is graded on train scenarios by the zero-token arms and on the end-of-run
  production-model exam, never by this number.
- The bug rung exists (`fm prove --bugs`, prove.bug_candidates: a Haiku child per hot file, kept only on a red
  test), and no exam arm or session path measures it.
- The tool rung's registry (find.py TOOLS) holds ruff, go vet and gosec only: nothing for ts, js or rust, three of
  the spec's four languages. The dep finder sees undeclared imports only; no path reads version advisories.
- No path in find.py or scout.py reads a project's open issues or CI history; louhi already renders issue scenarios.
- `fm scout --slow` runs `fm find` only on the user's own projects, at most 3 self-proving leads a day
  (CHANGELOG.md:750); gen-0 §2 #1 asks it to watch any project.
- `fm find --blindspots` files one "add a rule, tool or check" task a day; nothing writes and validates that rule.
  `bench guard --mutate` (T-3273) and `exam gen --from-repo` (T-2978) mutate code, the first on Sampo's modules only.

## Missions
| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-initiative-session-default.md | #1 Initiative, #9 | session arm under the free arm on the same scenarios (3); session false alarms above the finders' 0 (3); ladder, bug rung and prove not on the default no-request path (3) | — |
| 2 | mission-initiative-exam.md | #1 Initiative, #6 | no foreman arm on s21-013 and no graded #1 line (3); recall per language and per defect kind with child-authored scenarios in languages and kinds fm find wasn't written for (3); real-history replay as a zero-token arm every generation (3) | — |
| 3 | mission-initiative-logic-bugs.md | #1 Initiative, #6 | logic-bug recall 0/72 planted and 0/26 real (4); dynamic signals on any repo: coverage, property and mutation tests aimed at hotspots (3); AI review on hotspots proven red-first and measured by an arm (3) | 2 |
| 4 | mission-initiative-ecosystem-rung.md | #1 Initiative, #5 | analyzers chosen from stack cards for every stack, not a three-tool list (3); rotten and vulnerable dependency versions (3); a missing tool queued through #5, never self-installed (3) | 2 |
| 5 | mission-initiative-project-signals.md | #1 Initiative, #10, #11 | open issues and feature requests become ranked, proven leads (3); CI flakes from reruns and run history, not a lexical rule (3); value ranking across defects, issues and features (3) | 2 |
| 6 | mission-initiative-any-project.md | #1 Initiative, #11 | scout watches any project, not only Foreman and the user's own (3); a cold repo runs adopt, ladder, prove, fix on lanes and a receipt unattended (3) | 1 |
| 7 | mission-initiative-history-taught.md | #1 Initiative, #7 | finders taught by the repo's own fix history: each blind spot writes a rule, tool config or review prompt, kept only when it catches its miss and later held-back fixes with 0 false alarms on clean renders (4) | 2, 3 |

#13's first working version is what runs this tower: `fm genesis --tower` and Kalevala (T-3843) drive its steps.
Gen 2's Seed is to be written by `fm genesis --tower aspect-1-initiative seed 2` (gen-0 §3), not by hand. #13's own
exam has no graded line yet; the aspect-13 tower owns it, so nothing here counts #13 as done.

## How the Missions were ranked
Largest measured tier 3-4 gap first, dependencies honoured. Mission 1 opens because the standing rule puts a free
arm beating the session arm first. Mission 2 is next because every later Mission, critique and selection here is
graded by it. Mission 3 holds the largest recall hole (0/72 and 0/26). Missions 4 and 5 close §2 #1 clauses with no
path today (ecosystem tools, rotten deps, CI flakes, open issues, missing features). Mission 6 is the clause "grows
fm scout into watching any project". Mission 7 is the generation's moonshot-grade Mission: tier 4, spike first
(`fm lane new ID --spike`), judged on held-back fixes it would have caught.

## Order of work
1 and 2 first (either order; neither depends on the other), then 3, 4 and 5, then 6, then 7. An L stays in the main
thread; its open S/M briefs run in parallel lanes, merged in Mission order. After each Mission, its critique
(gen-1/critique-<name>.md: exam scenarios closed vs planned on train, outside signals (fm outcomes, fm second, the
free arms, the Haiku smoke run as a breakage signal only), coverage cells filled, not-yet items added or retried,
what failed, what the next Seed should change). Then selection, the drift check, the completeness sweep (gen-0 §7),
and gen 2's Seed from `fm genesis --tower aspect-1-initiative seed 2`.

## Every Mission carries these (do not restate gen-0; point to it)
- Shape: its §2 #1 clauses, the gaps above it closes, the #1 coverage cells it fills in this tower's coverage.md
  (one `## <area>` per row, one `- <stage> × <surface>: F|I|N/A: …` line per cell), the exam kinds it adds and how
  each is graded (≥ 9 per kind so the held-out third is ≥ 3). Scenarios that rank gaps or grade done are authored
  by a separate tool-less child (`fm exam gen --author child`) that never sees Foreman's code or the Missions;
  template scenarios (`--author self`) are a free fixture, never the score that ranks gaps. 3+ approaches including "use what exists" and "do less" with the choice and why, an
  ambition tier per idea set by the gap it closes (≥ 70% of what gets built is tier 3-4), an `fm intake` block with
  a `## Grounding` bullet per brief naming the code that lacks it, and done-when.
- Process: `fm mission`; `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen <earlier ideas.md>` with
  fitted lenses (for #1: the unfamiliar repo, the language it wasn't written for, the cost of a false alarm, the
  maintainer who reads the receipt) plus inversion, sci-fi (the 2030 version worked back to a slice buildable today)
  and self-modification, and ≥ 2 lenses it invents and defines in its pack. Re-read not-yet.md for #1 items first.
  Tier 4 or uncertain → spike; two credible designs → `fm lane race`; tests red first; close with `fm task finish`.
- Detection order (the user's standing rule for #1, quoted): "fm find stays the free first pass, and detection
  beyond it is never hand-written per language. In order: the repo's own and the ecosystem's standard tools found
  from manifests and stack cards (missing ones queued through #5); tree-sitter for structural rules; dynamic signals
  (tests, coverage, fuzz, property and mutation tests, running the app, git bug-fix hotspots); AI review aimed at
  those hotspots, each finding proven by fm find prove or dropped; a bug any other path found that no finder caught
  is a blind spot that becomes a new rule, tool or check". Recall is reported per language and per defect kind.
- Reach: each capability is called by a real session path (session start, fm next, the drive, a skill or a hook)
  and works on every surface it belongs on: Claude Code (/sampo:initiative, hooks), fm code, the `find` MCP tool for
  other agents and Desktop, the site's Initiative page, and a pane or status line where it has state.
- Testing cadence (the user's standing rule): every generation runs the zero-token arms (finders, oracle, empty) on
  all scenarios plus at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides
  done or selection; the full foreman-vs-plain exam runs at the end of the run on the production model.
- Lean (gen-0 §6): subtract as you add. Mission 4 retires a hand-written lexical finder wherever a standard tool
  matches its recall with 0 false alarms; Mission 3's arm replaces no proof, it adds a measured one. Hook p95, rules
  size and injected context may not grow.
- gen-0's MUSTs and NEVERs, verbatim (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Boundaries specific to #1
- Fixes found in another project stay on that project's lanes with a receipt; nothing is pushed or merged there
  without its grant, which goes into the final report.
- A forge read (`gh issue list`, `gh run list`) runs only under the project's grant; without it Mission 5 uses local
  signals (test reruns on a throwaway copy, the repo's own issue and TODO files, CI config) and the grant waits in
  the final report. Tools a stack lacks are found with `fm plugins find` and queued as install grants, never installed
  by the session.
- History-taught finders (Mission 7) learn only from the project's own git history and its own scenarios.

## Done for this tower
gen-0's DONE-WHEN, read for #1: every #1 exam kind passes its held-out scenarios at the scorecard's bar on the
production model, the clean renders file nothing, recall is printed per language and per kind, the completeness
sweep is clean, and two generations in a row find no remaining tier 3-4 #1 gap.

## Retry and stop rules
- A step that fails with two genuinely different approaches → `fm decide` the diagnosis; the idea goes to
  not-yet.md with its blocker, the approaches tried and what would unblock it; the task is blocked, not dropped.
- A Mission whose exam scenarios need protected core → build the candidate in a worktree, queue `fm ask ID core`,
  and count the scenario as waiting on the user, not closed.
- Usage limits are waited out; a test or an exam scenario is never traded for tokens.
