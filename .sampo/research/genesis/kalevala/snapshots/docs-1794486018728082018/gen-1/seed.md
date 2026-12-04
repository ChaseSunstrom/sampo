# Seed — generation 1 (tower docs)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (Docs is this tower's focus,
so its generations work the docs gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN there. Read
for it: gen-0.md and spec.md here; the root tower's coverage.md (its "## Docs" row) and gen-4/gap-map.md; the code under
plugin/lib/sampo; the root exam.jsonl and fm exam scorecard; the ledgers of the 15 projects Sampo runs in; the gen-1
seeds of the sibling towers aspect-6-verifying-anyth and aspect-10-beyond-code. This tower has no gap-map.md,
coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Docs" here means two things: Sampo keeping any project's documentation true, complete and usable on its own, and
Sampo's own docs (gen-0's MUST: "docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's
user-facing"). Sampo already has parts for both:
- Drift: sampo docs (docs.py, report-only): paths that don't exist and npm/make commands that aren't defined, from
  token and regex detectors reused from tidy; docs.claims checks flags and subcommands of the repo's own CLI (T-2381).
- Backing: sampo docs --trace (doctrace.py, T-3287): each claim with the code lines that back it; --since REF names the
  claims whose backing moved.
- Proof: sampo prove --docs (prove.py) runs the documented commands, once the user has said yes for the tree
  (prove.py:571); core.PROOF_KINDS "docs" (core.py:5917) counts a done task without that proof, after the close.
- At finish: task_docs (docs.py:420) checks only the docs the session names in its docs impact (they exist and add no
  drift); _changelog_line (cli.py:1603, T-3500) writes the CHANGELOG line. A site page is a standards line in
  mandate.py:593, checked by nothing.
- Writing: the sampo:write-docs and sampo:readme-visuals skills, readme.py (README screenshots), site/pages.py (site
  pages built from the code), MASTER.md as an index plus docs/map shards with size tests (T-2915).

What is missing, from signals Sampo didn't author first:
1. **No graded docs score, and a one-family exam.** fm exam scorecard rows 1, 6 and 10 each say "no graded … docs …
   scenarios yet". louhi.py plants one docs defect family: "the README calls @page@() by the name @alt@()"
   (louhi.py:135). A wrong default, a stale flag, an example that no longer runs, a signature that changed, a broken
   link or anchor, an install step that fails, a public API with no docs and a user-visible change missing from the
   CHANGELOG have no scenario.
2. **The finder is shallow and noisy on Sampo's own tree.** sampo docs reports 27 findings here today. Some are false
   alarms: a template placeholder (docs/adr/NNNN-decision-title.md in the ADR playbook) and paths that live in the
   state folder, not the repo (research/genesis/exam.jsonl, named in site/genesis/gen-0.md). gen-0 §7 wants docs drift
   at zero at every sweep, so a false alarm either blocks the sweep or teaches sessions to ignore it.
3. **Sessions don't call it.** fm prove --docs runs appear in 2 of the 15 project ledgers (74 runs); sampo docs --trace
   appears in none. Nothing at finish asks which claims a task's diff made stale.
4. **Docs owed by a change are typed, not derived.** finish trusts the docs impact a session writes. No check reads
   the surfaces a change adds (a verb, a flag, a skill, a hook, an MCP tool, a config key) and names the MASTER.md
   line, README section, help text or site page it now owes.
5. **Nothing tests whether the docs work for a reader.** Every check compares text to code; none has a reader follow
   the README from a clean folder and report where it got stuck, which is gen-0 §2 #6's "does it do what the user
   meant" for docs.
6. **Coverage is thin.** The root coverage.md "## Docs" row fills 5 of its 64 cells; this tower has no coverage.md
   (fm genesis check: ✗ coverage).

Every Mission is judged by one question: after it, does Sampo, in a project it has never seen, find the docs that are
wrong, missing or unusable, prove each with a red run, fix them in a lane with the fix proven, and keep its own docs
whole as it changes, with a held-out score that says so? A Mission that only adds a report, or a verb no session path
calls, is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-6's mission-verify-by-default owns running the existing proof
kinds by default and checking behavioural doc claims ("retries three times"); aspect-10's mission-beyond-initiative
ranks non-code findings, and its mission-beyond-genesis owns projects with little or no code. This tower supplies the
docs finders, runners, exam families and writers those Missions call. Whichever lands first builds a shared part; the
other reuses it and says so in its critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-docs-exam.md | #6, #1, #10 | docs defect families beyond the renamed function: stale flag, wrong default or config key, example that no longer runs, changed signature, broken link or anchor, failing install step, undocumented public API, change missing from the CHANGELOG, plus a clean-docs control for false alarms, in at least 6 languages (3); child-authored docs scenarios and the first graded docs line on the train split (3) | — |
| 2 | mission-docs-truth.md | #6, #1 | examples run through each ecosystem's own runner in a throwaway copy, signatures and options read by parsers and the built CLI's help, links and anchors read from the markdown tree (3); false alarms on Sampo's tree removed by structure, not an ignore list, and its docs drift brought to zero (3) | 1 |
| 3 | mission-docs-owed.md | #6, #4, #12 | the docs a change owes, derived from its diff: claims whose backing it moved (doctrace in reverse) and surfaces it added with no MASTER.md line, README section, help text, site page or CHANGELOG line, checked at finish (3); screenshots and diagrams whose backing changed re-rendered (3) | 1, 2 |
| 4 | mission-docs-write.md | #10, #4 | a red or owed docs finding fixed by Sampo in a lane: reference sections regenerated from the source of truth, the prose around them rewritten, the result proven by Mission 2's runners (3); a README with a quickstart that runs, for a project that has none (3) | 2, 3 |
| 5 | mission-docs-walkthrough.md | #6, #2, #10 | a cold reader that sees only the docs follows them step by step in a throwaway folder, offline; each step where it gets stuck, guesses or gets a different result is a red finding with its transcript as the repro (4) | 1, 2 |
| 6 | mission-docs-self.md | #7, #12 | Sampo's own docs as one checked system: every command in rules, skills, playbooks, hook text, MASTER.md and site pages parsed against the real CLI tree (3); sampo which answers graded against questions from real sessions (3); dead verbs and cards pruned from the docs as the code goes (2) | 2 |
| 7 | mission-docs-genesis.md | #13, #1 | fm genesis spec writes a docs row for any project, fitted to its kind (library, CLI, service, plugin), with its own exam kinds; initiative ranks docs findings beside code ones, each with a red run (3) | 1 |
| 8 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 13 tiered gaps, 12 are tier 3–4 (one tier 2, Mission 6's pruning), above gen-0 §3's 70%.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **docs-exam.** louhi.py (KINDS, the docs family at louhi.py:135, the README template) and the scorecard rows above.
   Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per docs area, starting from "What
   this generation is for") and coverage.md (the Docs row first: all 8 stages × 8 surfaces, each cell F, I or N/A,
   grounded in a file that exists today). Every family has a hidden answer key naming the doc line and the code it
   contradicts. The scenarios that grade come from fm exam gen --author child; its own templates are a free fixture
   only. Session path: fm exam scorecard, which the next Seed and fm next read.
2. **docs-truth.** docs.py (scan, claims), doctrace.py and prove.py (cmd_prove, DOCS_RUN_T). The checks come from the
   ecosystem (standing intent 5): python -m doctest or pytest --doctest-glob, cargo test --doc, go test's Example
   functions, tsc --noEmit for TypeScript snippets, the built CLI's --help, Python's ast for signatures, a markdown
   parser for links and anchors; a regex detector a structure-aware one replaces goes in the same task. Running
   documented commands stays behind prove.py's existing yes; examples run in a throwaway copy with no network. Session
   path: fm find --rank in an unfamiliar repo and fm prove --docs at finish.
3. **docs-owed.** doctrace.py (its --since already names claims whose backing moved), task_docs and _changelog_line,
   readme.py for images. The surfaces come from the code itself: the argparse tree, the skills folder, hooks.json, the
   MCP tool list, config schemas. gen-0's completeness MUST becomes a finish check that names each missing piece,
   instead of mandate.py's standards line. Session path: fm task finish and sampo check.
4. **docs-write.** The sampo:write-docs skill and Mission 2's runners. Regenerated sections sit between markers so a
   rerun replaces only them; prose is drafted on the cheapest model that passes Mission 2's proof, and a fix that
   doesn't pass it isn't kept. Session path: a docs finding from fm find becomes a lane, closed by fm task finish.
5. **docs-walkthrough.** fm prove --docs (it runs commands today, not a reader) and the exam's install and quickstart
   families. The reader is a child with no view of the source tree and no network (gen-0 §5); what it may run is fenced
   to the throwaway folder. Session path: fm task finish on a task that touched a README, quickstart or how-to, and fm
   find in an unfamiliar repo.
6. **docs-self.** docs.claims (its CLI-flag check, extended to rules, skills, playbooks and hook text), core.master_text
   and the MASTER.md size tests, sampo which. The questions that grade sampo which come from real sessions' ledgers,
   never written for the test. Session path: sampo check and the drive's self-improvement pass.
7. **docs-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, where docs is only a kind under #1, #6 and #10.
   Its exam: held-out generated projects of each kind, with planted docs gaps, which the tower fm genesis runs there
   has to close. Session path: fm genesis draft from a one-line or empty request.
8. **moonshot.** See below.

## Moonshot

- Far-domain lens: epidemiology. Borrow a mechanism from it that no harness has (contact tracing, a reproduction
  number, sentinel surveillance, herd immunity) and say what it becomes for docs. One candidate to weigh, not a pick:
  when one claim is found stale, trace every doc that shares its backing or copied its text (README, site, MASTER.md,
  skill descriptions, the other projects Sampo runs in that quote the same API), and give each backing file a
  reproduction number that predicts which claims go stale next, so Sampo re-proves those first.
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
  to docs (the newcomer, the maintainer after a rename, the API consumer, the translator) plus inversion (how docs
  checking fails or gets gamed: a check that passes on a doc nobody can follow), sci-fi (the 2030 version worked back to
  a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack; not-yet.md read first;
  tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first tests; fm task finish
  with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at docs.py's regex detectors that parsers replace, the overlap
  between the living-docs playbook and the sampo:write-docs skill, and sampo docs --trace as a separate verb once
  finish calls it; each goes only with evidence. Hook p95, rules size and injected context may not grow.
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

Mission 1 first: gap-map.md and coverage.md, then the exam families every other Mission is graded on. Then 2. Then 3,
5, 6, 7 and 8 in parallel lanes up to fm lane max, and 4 once 3 is merged (the user's steer of 2026-10-31: independent
Missions run in parallel lanes, merged in table order). After each Mission, its critique
(gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs plain on
held-out), coverage cells filled, not-yet items added or retried, what failed, what the next Seed should change).
After all: selection, the drift check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's Seed,
written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a routing or rules change) → a candidate built in a worktree, fm ask ID core
  queued for the end, counted as waiting on the user, not closed.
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
