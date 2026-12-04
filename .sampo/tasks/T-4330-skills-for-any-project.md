---
id: T-4330
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4327, T-5275, T-5276, T-5277, T-5278, T-5279, T-5280, T-5281]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:48Z
parent: T-4236
batched_in: T-6732
---
# Skills for any project
## Raw request
> Milestone m5 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): Skills for any project. Outcome: the panel, diagram and README skills produce the same quality in another project from one command
## Interpretation
the panel, diagram and README skills produce the same quality in another project from one command
This milestone is part of T-4236's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4330.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the panel, diagram and README skills produce the same quality in another project from one command
- [ ] a project gets its architecture and flow diagram specs drafted from its real parts (every node cites a file that exists, groups are layers, edges are calls the scan found), never written from nothing — verify with `python3 plugin/tests/run.py test_readme_draft`
- [ ] one quality bar for every project: visuals.check holds its screenshots, diagrams, panels and README to the same gate list Sampo meets for its own figures, and exits 1 naming file and gate — verify with `python3 plugin/tests/run.py test_visuals_check`
- [ ] sampo visuals ROOT plans, drafts, draws, shoots when it can, places the snippets in the README and checks, in one command, and a rerun with nothing changed writes nothing — verify with `python3 plugin/tests/run.py test_visuals`
- [ ] the readme-visuals and board-panels skills lead with sampo visuals and name only verbs and actions the CLI has — verify with `python3 plugin/tests/run.py test_visuals_skills`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4330, then sampo big check T-4330  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-19T05:17:52Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:24Z big expand: repos=T-5275, gate=T-5276, draft=T-5277, place=T-5278, make=T-5279, skills=T-5280, stacks=T-5281
- 2026-11-19T06:23:46Z expanded by the milestone planner workflow: repos=T-5275 gate=T-5276 draft=T-5277 place=T-5278 make=T-5279 skills=T-5280 stacks=T-5281; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
## Design
note: finished, any project Sampo works in gets crafted figures from one command, sampo visuals: an architecture and a flow diagram drafted from its real parts, kit panels of its services, queues, jobs, stores and pipelines, screenshots of its running app, each dark and light in its own colours or the board style, held to the same gate list Sampo meets for its own figures, with the snippets placed in its README
interface: sampo visuals [make|check] [ROOT] [--cmd C | --url U] [--no-shots] [--into README.md] [--force] [--json], in plugin/lib/sampo/visuals.py with its shim plugin/lib/fmvisuals.py; make is the default action, read from one words positional (a first word that is not make or check is ROOT), since two optional positionals would read sampo visuals ROOT as an unknown action
interface: visuals.make(root, cmd=None, url=None, shots=True, into=None, force=False) returns {figures: [{kind, files, snippet, source}], notes, faults}; it calls only existing functions: readme.plan, readme.draft, readme.diagram, panels.plan, panels.render, readme.shots, visuals.place, then visuals.check
interface: readme.draft(root) returns {architecture, flow, parts, skipped, reason}: two specs readme.load_spec accepts, built on readme.scan(root, parts=True) from T-3733; sampo readme draft [--root DIR] [--force] writes them to docs/assets/diagrams/architecture.json and flow.json (a new action beside plan, shots, diagram and check: the positional of sampo readme diagram is a SPEC.json, so a diagram --plan ROOT form would overload it)
interface: visuals.place(readme, snippets) writes the snippets between two sampo-figures marker comments and returns whether it wrote
interface: visuals.check(root) returns {gates, faults}; GATES is one constant tuple (readme check files, alt text, pairs, budgets and walls; works figure gates; panelkit.check_svg; private text and foreign names; panels qa on each panel spec), the same for every project, Sampo included
interface: the panel spec of a project lives at docs/assets/panels/panels.json beside the SVGs panels.render writes there; visuals.check runs panels qa on every spec json in that folder
interface: plugin/tests/stackrepos.py builds four fixture repos that every test of this milestone uses: pyapi, nodeq and gocli moved out of the T-3733 test_panels.py (one copy, test_panels imports them), and webapp (pages, its own DESIGN.md and a start command)
decision: readme.draft takes the architecture nodes and edges from panels._arch over readme.scan(root, parts=True) (T-3733), one derivation for panels and diagrams, and adds groups as layers (entry and routes, work, stores and services); the scan finds parts, not a call graph, so an edge is a link the scan found (serves, enqueues, runs, reads and writes, a dependency), never a guessed call: that is what calls the scan found means in criterion 2
decision: a spec file that exists is drawn as it is, never redrafted over hand edits, and a screenshot that exists is kept (an app pixels change run to run); --force redrafts and retakes them
decision: a rerun with nothing changed writes nothing: make renders each figure into a temp folder and copies only files whose bytes differ, the snippets built on the final paths; readme.diagram and panels.render stay as they are
decision: with --into the snippets go between two sampo-figures marker comments in the README, product first, then how it works; text outside the markers is never touched; without --into they are printed
decision: shots run only with --cmd, --url or a start command readme.plan found, and tests patch readme.shots with a stub shooter; a project with no app gets a note, not a failure
decision: no model is called anywhere in the chain: specs come from the scan, the gate is code; a figure the scan cannot draft stays with the skill and the session
decision: foreign names: another project figures carry its own names only; the gate flags Sampo names (Sampo, Foreman) and task ids (T- and digits) besides readme.private_hits, in a project whose own name is not Sampo, so this repo passes the same gate list under its own name
decision: the skills test reuses test_docexamples.examples and check to hold every sampo command a skill names to the parser, not a second parser walk
decision: approaches weighed: one verb over the existing functions (chosen); a skill that chains the single verbs (ruled out: not one command, quality varies by session and model); a workflow or calling card per figure (ruled out: a model for mechanical work); copying the skills and scripts into the other repo (ruled out: drifts from the kit, and the plugin already serves every project)
relied on: T-3703 (done: the readme-visuals skill and sampo readme plan, shots, diagram, check: readme.py plan 323, shots 501, load_spec 595, diagram 908, check 1054), T-4910 (done and merged: scannable READMEs, walls flagged by readme check), T-3733 (built in a workflow worktree, not merged: sampo panels plan, panels._arch, readme.scan parts, the board-panels skill and its routing, the pyapi, nodeq and gocli builders), T-3662 (done: the kit and sampo panels render), T-4327 (the milestone this one waits on: sampo panels qa is its child k9, plugin/lib/sampo/panelqa.py, not yet a task)
note: T-4914 (built in its lane, not merged: readme check --prose, about 116 lines in readme.py and 7 in cli.py) touches the draft child files; whichever lands second rebases, no ordering needed
note: related, not planned here: T-3871 (captured: full-page shots) is adopted with sampo big adopt when this starts, never copied; T-3734 (active: --html and --term) is not needed for README figures; T-4913 (active: the show-it skill) is the close-time capture procedure, not figures for a project; Sampo own README and site are T-4331
## Breakdown
[repos] Four fixture stacks for every test
type: FEATURE
tier: S
files: plugin/tests/stackrepos.py, plugin/tests/test_panels.py, plugin/tests/test_stackrepos.py
covers: 2
criterion: stackrepos builds four repos in a temp folder (pyapi, nodeq and gocli moved out of test_panels.py, and webapp with pages, its own DESIGN.md and a start command), none holding a Sampo file; readme.scan(root, parts=True) finds the parts each promises, readme.palette reads the webapp DESIGN.md and readme.plan finds its start command; test_panels builds its repos from stackrepos and stays green :: python3 plugin/tests/run.py test_stackrepos test_panels
step: failing test_stackrepos.py, then stackrepos.py with the three builders moved from test_panels.py and webapp added; test_panels imports them

[draft] Diagram specs drafted from the repo real parts
type: FEATURE
tier: M
files: plugin/lib/sampo/readme.py, plugin/lib/sampo/cli.py, plugin/tests/test_readme_draft.py, docs/map/files-lib-3.md
after: repos
covers: 2
criterion: readme.draft and sampo readme draft write an architecture and a flow spec for the four stackrepos fixtures; each passes readme.load_spec, every node cites a file that exists, groups are layers, every edge is a link the scan found (serves, enqueues, runs, reads and writes, a dependency), an existing spec is kept unless --force, and an empty repo writes nothing and says why :: python3 plugin/tests/run.py test_readme_draft
step: failing tests in test_readme_draft.py over the four stackrepos fixtures and an empty repo
step: readme.draft over readme.scan(root, parts=True) and panels._arch, the draft action with --force on sampo readme, and the fmreadme map line

[gate] One quality bar: visuals.check
type: FEATURE
tier: M
files: plugin/lib/sampo/visuals.py, plugin/lib/fmvisuals.py, plugin/tests/test_visuals_check.py, docs/map/files-lib-4.md, MASTER.md
covers: 3
criterion: visuals.check(root) runs the one GATES tuple (readme check files, alt text, pairs, budgets and walls; works figure gates; panelkit.check_svg; private text and foreign names; panels qa on each spec in docs/assets/panels) over docs/assets and the README of any project; a seeded fault per gate fails naming file and gate, a figure naming Sampo or a task id in a fixture fails foreign names, a clean set passes, and the gate names are the same for this repo and a fixture :: python3 plugin/tests/run.py test_visuals_check
step: failing tests with one seeded fault per gate in a temp project, then check() in visuals.py calling the existing checks plus the foreign-names scan, its shim, MASTER bullet and map line

[place] README snippets between the sampo-figures markers
type: FEATURE
tier: S
files: plugin/lib/sampo/visuals.py, plugin/tests/test_visuals_place.py
after: gate
covers: 4
criterion: visuals.place(readme, snippets) writes the snippets between two sampo-figures marker comments, product first then how it works, adds the markers after the first heading when the README has none, leaves every byte outside them as it was, leaves the file untouched when nothing changed, and refuses a README with one marker or a marker inside a code fence, saying why :: python3 plugin/tests/run.py test_visuals_place
step: failing test_visuals_place.py, then place() in visuals.py

[make] sampo visuals: a project figures in one command
type: FEATURE
tier: M
files: plugin/lib/sampo/visuals.py, plugin/lib/sampo/cli.py, plugin/tests/test_visuals.py
after: draft, place
covers: 4
criterion: sampo visuals ROOT runs readme plan, drafts and draws the diagrams, plans and renders the panels into docs/assets/panels, shoots when --cmd, --url or a found start command allows (a note when not), places the snippets with --into, keeps hand-edited specs and existing screenshots unless --force, ends with visuals.check and exits 1 naming each fault; a second run with nothing changed writes no file :: python3 plugin/tests/run.py test_visuals
step: failing tests on two stackrepos fixtures with readme.shots patched to a stub shooter
step: make() in visuals.py: each figure rendered into a temp folder and copied only when its bytes differ, then place() for --into and check()
step: register sampo visuals in cli.py: one words positional (make or check, else ROOT and make), --cmd, --url, --no-shots, --into, --force and --json

[skills] The skills lead with sampo visuals
type: FEATURE
tier: S
files: plugin/skills/readme-visuals/SKILL.md, plugin/skills/board-panels/SKILL.md, plugin/tests/test_visuals_skills.py
after: make
covers: 5
criterion: readme-visuals and board-panels name sampo visuals as their first step and the single verbs (sampo readme draft, diagram, shots, sampo panels plan, render) as the way to redo one figure, stay under 6000 characters with the core in the first 3000, and every sampo command they name parses, held by test_docexamples.examples and check :: python3 plugin/tests/run.py test_visuals_skills
step: failing test_visuals_skills.py, then the first step of both skills rewritten around sampo visuals

[stacks] Four stacks, one bar: the end-to-end proof
type: FEATURE
tier: S
files: plugin/tests/test_visuals_stacks.py
after: make
covers: 1
criterion: in a fresh copy of each stackrepos fixture (no Sampo files in it) sampo visuals makes a diagram pair, panel pairs and README snippets, every figure passes visuals.check, the webapp with its own DESIGN.md is drawn in its colours and the others in the board style, and no figure or snippet names Sampo, a task id or a private path :: python3 plugin/tests/run.py test_visuals_stacks
step: the four-stack test over visuals.make with a stub shooter; a fault it finds is fixed in the owning file with a logged scope widening, or captured
## Integration
criterion: the whole chain holds in another project: the four-stack proof, the one command, the README placer, the one gate, the drafted diagrams, the shared fixtures, the skills, and the panels, readme and doc-example suites they build on pass together :: python3 plugin/tests/run.py test_visuals_stacks test_visuals test_visuals_place test_visuals_check test_readme_draft test_stackrepos test_visuals_skills test_panels test_readme test_docexamples
covers: 1
## Children
repos → T-5275  Four fixture stacks for every test  (block 1d220da0)
gate → T-5276  One quality bar: visuals.check  (block c17d48e4)
draft → T-5277  Diagram specs drafted from the repo real parts  (block 47756738)
place → T-5278  README snippets between the sampo-figures markers  (block 20c43bdc)
make → T-5279  sampo visuals: a project figures in one command  (block 29b4cfcf)
skills → T-5280  The skills lead with sampo visuals  (block 3f41102d)
stacks → T-5281  Four stacks, one bar: the end-to-end proof  (block 139adc87)
