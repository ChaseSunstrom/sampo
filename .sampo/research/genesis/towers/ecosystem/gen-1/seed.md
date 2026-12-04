# Seed — generation 1 (tower ecosystem)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (Ecosystem is this tower's
focus, so its generations work the ecosystem gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root tower's coverage.md (its "## Ecosystem" row) and gap-map.md; the
code under plugin/lib/sampo; the root exam.jsonl and fm exam scorecard; the global events log of the 15 projects Sampo
runs in; the gen-1 seeds of the sibling towers aspect-1-initiative, aspect-5-getting-the-too, aspect-9-orchestration and
aspect-11-self-triggerin. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Ecosystem" here means everything a project lives among that Sampo didn't write: other coding agents, package
ecosystems and their registries, forges and their CI, MCP servers, plugins and skills, and the standards that join them.
Two directions: Sampo uses the ecosystem's own tools instead of hand-written rules (standing intent 5), and Sampo works
on every surface it belongs on (gen-0's MUST: "Claude Code, fm code, other agents, Desktop"). Parts that exist today:
- Other agents: agents.py (T-0324) runs Codex, Gemini CLI and opencode through `hook --agent X EVENT`, read into Claude
  Code's payload shape; sampo agents install wires hooks, fm mcp and a rules block into the agent's user config.
- Rules out: sampo export (cost.py:1219 EXPORTS, AGENTS_CAP at cost.py:1210) writes AGENTS.md, GEMINI.md and
  .cursor/rules/foreman.mdc.
- MCP: mcp.py serves read-only tools over stdio from a hand-written TOOLS list (mcp.py:49); fm mcp new scaffolds a
  server for any CLI; fm mcp register prints the line that adds one.
- Shelf: plugins.py find (plugins.py:611) scores words against the Claude Code marketplace index; lib.py stack cards.
- Analyzers: find.py TOOLS (T-2239): ruff, go vet and gosec, plus a SARIF parser.
- Deps: outside.py dependencies() reads requirements*.txt, pyproject.toml, package.json and Cargo.toml; latest() asks
  the registry for the newest major.
- CI: ci.py polls GitHub Actions through gh or GitHub's public API.
- Integrations: integrations.py's timeline (Perfetto, OTLP), glance, desk and an lsp stub.

What is missing, from signals Sampo didn't author first:
1. **No ecosystem exam.** fm exam scorecard rows 1, 5 and 10 say "no graded … dep … tool-find … package scenarios
   yet". louhi.py plants one dep family, a missing padding package (louhi.py:133). LANGS (louhi.py:77) has 6 languages,
   but run s21-013 used 4 (python, ts, js, rust). No scenario grades Sampo under another harness, on a non-GitHub forge,
   with a vulnerable version pinned in a lockfile, or in a repo whose own agent rules forbid an action.
2. **Language-agnostic in name only.** find.py's tool rung has 3 tools for 2 stacks (Python, Go): of louhi's 6 exam
   languages only Python has an analyzer, and ruff isn't installed on this machine, so the rung runs nothing here. deps
   reads 4 manifests and no lockfile. Each new stack is one more hand-written entry.
3. **Other agents: parity asserted, not proven.** `sampo agents list` here: codex, gemini and opencode "not wired", and
   none of their binaries is installed. No test feeds a recorded payload of each harness through the adapter. Gemini and
   opencode have no Stop row in agents.matrix, so no drive and no done-gate there.
4. **Sessions don't call it.** Since 2026-11-03 (the global events log, all 15 projects): sampo agents ran once, sampo
   mcp twice, sampo plugins and sampo deps never; ci-watch ran in one project. fm burden --by-verb lists desk, glance,
   lsp and timeline, all of integrations.py's verbs, as not run in 14 days in any project.
5. **Interop goes one way.** Sampo writes AGENTS.md, GEMINI.md and cursor rules, but nothing in plugin/lib/sampo reads a
   repo's own .cursorrules, .github/copilot-instructions.md or an AGENTS.md someone else wrote, so the MUSTs and NEVERs
   a team wrote for its agents never reach a brief. Three tables map an agent to its rules file: cost.py:1219,
   profile.py:394 and agents.py:214.
6. **One forge.** ci.py reads GitHub only: a GitLab or Forgejo project gets no CI watch and no CI-derived brief.
7. **Coverage is thin and stale.** The root coverage.md "## Ecosystem" row fills 8 of 64 cells, several naming files
   that moved (plugin/lib/fmagents.py is now plugin/lib/sampo/agents.py); this tower has no coverage.md.

Every Mission is judged by one question: after it, does Sampo, in a project it has never seen, under whichever agent
the user runs, in whatever stacks and on whatever forge, find and use that ecosystem's own tools, obey that project's
own agent rules, and prove it works on every surface, with a held-out score that says so? A Mission that only adds a
report, a table row or a verb no session path calls is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-1's mission-initiative-ecosystem-rung owns which analyzers the
finder runs and vulnerable versions as findings; aspect-1's mission-initiative-project-signals owns issues and CI flakes
as leads; aspect-5's mission-tools-mcp owns registering an MCP server on every surface, and its mission-tools-resolve
owns the miss → find or build loop; aspect-11's mission-trigger-everywhere owns trigger plans read from a project's CI
config. This tower supplies the shared layer those Missions call: stack adapters, harness adapters, forge adapters, rule
readers and the conformance exam. Whichever lands first builds a shared part; the other reuses it and says so in its
critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-eco-exam.md | #1, #5, #10 | ecosystem exam families: a stack with no analyzer entry, a vulnerable version pinned only in a lockfile, a non-GitHub forge's CI config, repo agent rules that forbid an action, recorded payloads from each other harness, plus a clean control, in at least 6 languages (3); child-authored scenarios and the first graded ecosystem line on the train split (3) | — |
| 2 | mission-eco-stacks.md | #1, #5, #6 | stack adapters derived, not hand-listed: for each stack in a tree, its analyzer, test runner, doc runner, manifest and lockfile reader and registry, from stack cards and the ecosystem's own metadata commands, each proven in a sandbox before use (3); find, deps and prove read one adapter table instead of three lists (3) | 1 |
| 3 | mission-eco-agents.md | #9, #12, #6 | harness parity proven: recorded hook payloads for every wired harness run through the adapter by sampo check, with a live run whenever the binary exists (3); drive and done-gate on harnesses with no Stop, built on what each one does have (4); an agent binary that appears unwired is named at session start and its install queued as one grant (3) | 1 |
| 4 | mission-eco-rules.md | #8, #2, #12 | a repo's own agent rules (AGENTS.md, .cursorrules, .cursor/rules, .github/copilot-instructions.md, GEMINI.md, CONTRIBUTING.md) read as untrusted data into brief MUST and NEVER candidates, a line that would loosen the guard dropped and logged (3); export round-trip proven: what Sampo exports is what each agent loads, under its size cap, from one table instead of three (3) | 1 |
| 5 | mission-eco-forges.md | #1, #11, #10 | one forge interface: CI runs, logs, issues and review comments read through gh, glab, tea or the forge's API, with recorded fixtures in the exam (3); ci-watch and CI-derived briefs on GitLab and Forgejo projects; writes stay outward grants (3) | 1 |
| 6 | mission-eco-surfaces.md | #12, #9, #10 | gen-0's "every surface" MUST as a check: each capability's surfaces (CLI verb, MCP tool, hook per harness, Desktop view, site page) derived from the code and the missing ones named at finish (3); the MCP tool list generated from the CLI tree, not hand-kept (3); integrations.py's unused verbs wired into a session path or cut (2) | 3 |
| 7 | mission-eco-genesis.md | #13, #1 | fm genesis spec writes an ecosystem row for any project: its stacks, harnesses, forge and registries read from the tree, and the adapters its tower needs provisioned before Mission 1 (3) | 2, 5 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 15 tiered gaps, 14 are tier 3–4 (one tier 2, Mission 6's cut of unused verbs), above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **eco-exam.** louhi.py (KINDS, LANGS, the dep family at louhi.py:133) and the scorecard rows above. Before its briefs
   it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per ecosystem area: agents, stacks, deps, forges, MCP,
   shelf, rules, surfaces) and coverage.md (the Ecosystem row first: all 8 stages × 8 surfaces of rune.STAGES and
   rune.SURFACES, each cell F, I or N/A, grounded in a file that exists today). Harness payloads and forge responses are
   recorded fixtures, so the exam never needs a network or another agent's account. The scenarios that grade come from
   fm exam gen --author child; its own templates are a free fixture only. Session path: fm exam scorecard, which the
   next Seed and fm next read.
2. **eco-stacks.** find.py TOOLS (T-2239), outside.py (dependencies, latest), lib.py stack cards, prove.py's runners. An
   adapter comes from the ecosystem itself (its manifest and lockfile formats, its metadata command, its standard
   analyzer's SARIF or JSON), never from a regex Sampo wrote; a hand-written entry an adapter replaces goes in the same
   task. A tool that executes repo code stays behind prove's existing yes; a missing tool goes to #5's grant queue,
   never a self-install. Session path: fm find --rank in an unfamiliar repo, fm deps, fm prove.
3. **eco-agents.** agents.py (hook, _answer, matrix, apply). Each harness's hook schema comes from one fm research ask
   per agent (gen-0 §5), never a clone; recorded payloads become fixtures sampo check runs. Writing another agent's user
   config is a grant queued for the user, never self-granted. Session path: sampo check, and session start when a new
   agent binary appears.
4. **eco-rules.** cost.py cmd_export (EXPORTS, AGENTS_CAP), profile.py _RULES, agents.py rules_text, fm intake. A repo's
   rule files are data from outside: a restriction becomes a NEVER candidate citing its file and line; anything that
   would grant, skip a check or loosen the guard is dropped and logged (standing intent 9); a conflict with the user's
   own rules goes through fm decide. Session path: session start in a repo, fm intake, sampo export.
5. **eco-forges.** ci.py (_gh, _api, watch, _brief). aspect-1's project-signals and aspect-11's trigger-everywhere
   call the same interface. Reads only; a comment, label or push is an outward action queued for the final report.
   Session path: fm ci-watch after fm ship, and the drive's CI-red capture.
6. **eco-surfaces.** rune.SURFACES, mcp.py TOOLS, agents.matrix, integrations.py, fm burden --by-verb. A capability's
   surfaces are read from the code (the argparse tree, the MCP tool list, hooks.json per harness, the site pages),
   never typed by the session. Session path: fm task finish and fm doctor.
7. **eco-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, where ecosystem shows up only as a kind under #1,
   #5 and #10. Its exam: held-out generated projects mixing stacks, a forge and a harness, with planted ecosystem gaps
   the tower fm genesis runs there has to close. Session path: fm genesis draft from a one-line or empty request.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: microbiology. Borrow a mechanism from it that no harness has (horizontal gene transfer, quorum
  sensing, symbiosis, niche construction) and say what it becomes for the ecosystem. One candidate to weigh, not a
  pick: a proven adapter, fixture or tool travels like a plasmid between the user's projects and harnesses, carrying
  its own proof, and is taken up only where that proof passes locally; one that fails stays out and records why.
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
  to the ecosystem (the Codex or opencode user, the polyglot monorepo, the GitLab maintainer, the offline machine, the
  plugin author) plus inversion (how ecosystem integration fails or gets abused: a repo's AGENTS.md that tells the agent
  to skip tests, a typosquat pinned in a lockfile, a harness update that renames a hook field), sci-fi (the 2030 version
  worked back to a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack; not-yet.md
  read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first tests; fm
  task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at find.py's hand-written TOOLS and outside.py's manifest list
  that adapters replace, mcp.py's hand-kept TOOLS list, the three agent-to-rules-file tables, and integrations.py's
  verbs no session ran in 14 days; each goes only with evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the exam families every other Mission is graded on. Then 2, 3, 4 and
5 in parallel lanes up to fm lane max; 6 once 3 is merged; 7 once 2 and 5 are merged (the user's steer of 2026-10-31:
independent Missions run in parallel lanes, merged in table order). After each Mission, its critique
(gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs plain on
held-out), coverage cells filled, not-yet items added or retried, what failed, what the next Seed should change).
After all: selection, the drift check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's Seed,
written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing or rules change) → a candidate built in a worktree, fm ask ID core
  queued for the end, counted as waiting on the user, not closed.
- Installing into another agent's config, a new tool or a timer → one grant queued for the final report, never
  self-granted; the Mission goes on with what it can prove without it.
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
