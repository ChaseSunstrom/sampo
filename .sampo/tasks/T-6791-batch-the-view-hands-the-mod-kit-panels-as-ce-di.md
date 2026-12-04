---
id: T-6791
type: FEATURE
tier: M
status: planned
priority: normal
scope: [MASTER.md, docs/map/files-lib-3.md, plugin/lib/fmmodkit.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/modkit.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/visuals.py, plugin/lib/sampo/watch.py, plugin/tests/test_measure_generation.py, plugin/tests/test_measure_refusals.py, plugin/tests/test_modkit.py, plugin/tests/test_pause_until.py, plugin/tests/test_readme_draft.py, plugin/tests/test_visuals.py, plugin/tests/test_visuals_place.py]
depends_on: [T-3733, T-3734, T-3736, T-4327, T-4336, T-5005, T-5164, T-5266, T-5275, T-5276, T-5290]
source: user
created: 2026-11-26T01:51:19Z
updated: 2026-11-26T01:51:19Z
asked: derived
batch: [T-5267, T-5277, T-5278, T-5279, T-5286, T-5314, T-5327, T-5670]
---
# Batch: The view hands the mod kit panels as ce…; Diagram specs drafted from the repo rea…; README snippets between the …
## Raw request
> T-5267: Child modkit of T-4329 (The mod and the terminal): The view hands the mod kit panels as cells and SVG
> T-5277: Child draft of T-4330 (Skills for any project): Diagram specs drafted from the repo real parts
> T-5278: Child place of T-4330 (Skills for any project): README snippets between the sampo-figures markers
> T-5279: Child make of T-4330 (Skills for any project): sampo visuals: a project figures in one command
> T-5286: Child gauge of T-4332 (The mined guard batch): sampo measure guard-false-refusals: false refusals a day
> T-5314: Child c2 of T-4335 (Operations): Every pause owned with its lift: sampo pause on --until, and an agent pause lifts itself
> T-5327: Child c4 of T-4337 (A generation is a GIANT task): sampo measure generation-landed-share
> T-5670: FEATURE: `sampo bisect --card NAME key=value...` uses a checker card as the pass or fail predicate @plugin/lib/sampo/cli.py
> CONTEXT: (C45, saving 3) bisect takes --run CMD only (cli.py:7294, first_bad :7175, bisecthunk.py:1); red trunk is already bisected and the culprit's task named (cli.py:7143-7171, nightly sentinel --bisect, train.py:1407); history is read by sampo why (map.py:1058). Cards cannot read .git (callcards.py:69), so only the predicate is missing. Tier hint: S.
> DONE-WHEN: a card predicate finds the same first bad commit as the equivalent --run command in a scratch repo :: python3 plugin/tests/run.py test_bisect_hunks -k card_predicate
## Interpretation
Reading 1: do T-5267, T-5277, T-5278, T-5279, T-5286, T-5314, T-5327, T-5670 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6791. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5267: sampo ui --json --kit 60 carries view.kit with a digest and an entry per panel of the live feed (key, n, kind, title, what, accent, stat, foot), frames for each as Raster-ready base64 whose every cell is a printable one-column BMP code point, none when --kit-have names the same digest, each panel SVG under 131072 characters with --kit-svg, and the poll draws nothing: it reads what the board-cache refresh drew — verify with `python3 plugin/tests/run.py test_modkit`
- [ ] T-5277: readme.draft and sampo readme draft write an architecture and a flow spec for the four stackrepos fixtures; each passes readme.load_spec, every node cites a file that exists, groups are layers, every edge is a link the scan found (serves, enqueues, runs, reads and writes, a dependency), an existing spec is kept unless --force, and an empty repo writes nothing and says why — verify with `python3 plugin/tests/run.py test_readme_draft`
- [ ] T-5278: visuals.place(readme, snippets) writes the snippets between two sampo-figures marker comments, product first then how it works, adds the markers after the first heading when the README has none, leaves every byte outside them as it was, leaves the file untouched when nothing changed, and refuses a README with one marker or a marker inside a code fence, saying why — verify with `python3 plugin/tests/run.py test_visuals_place`
- [ ] T-5279: sampo visuals ROOT runs readme plan, drafts and draws the diagrams, plans and renders the panels into docs/assets/panels, shoots when --cmd, --url or a found start command allows (a note when not), places the snippets with --into, keeps hand-edited specs and existing screenshots unless --force, ends with visuals.check and exits 1 naming each fault; a second run with nothing changed writes no file — verify with `python3 plugin/tests/run.py test_visuals`
- [ ] T-5286: sampo measure guard-false-refusals prints the false refusals a day over --window summed from every registered project ledger (with -p one project), counts a month tidy rolled into archive, reads 0 with none, and exits 1 above --max while accept-to-live keeps its output — verify with `python3 plugin/tests/run.py test_measure_refusals`
- [ ] T-5314: with FOREMAN_NOW pinned, a pause with --until lifts at that time whoever set it, an agent pause without --until lifts after sixty minutes, the user pause without a time stays on, an agent never shortens a user pause, each lift is logged as pause_off by expiry, and the bare sampo pause names owner and lift — verify with `python3 plugin/tests/run.py test_pause_until`
- [ ] T-5327: generation-landed-share prints the median landed share of the judged gens in the window from seeded kalevala_landed events as a fraction, exits 1 under --min and with no judged gen in the window, and accept-to-live still reads minutes — verify with `python3 plugin/tests/run.py test_measure_generation`
- [ ] T-5670: a card predicate finds the same first bad commit as the equivalent --run command in a scratch repo — verify with `python3 plugin/tests/run.py test_bisect_hunks -k card_predicate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5267: failing tests over a fixture snapshot; then modkit.view, its Raster encoding and its cache drawn in the board-cache refresh  <- CURRENT
2. [ ] T-5267: the --kit, --kit-have and --kit-svg flags of sampo ui, view.kit in watch.py, the shim, its MASTER bullet and its map line
3. [ ] T-5277: failing tests in test_readme_draft.py over the four stackrepos fixtures and an empty repo
4. [ ] T-5277: readme.draft over readme.scan(root, parts=True) and panels._arch, the draft action with --force on sampo readme, and the fmreadme map line
5. [ ] T-5278: failing test_visuals_place.py, then place() in visuals.py
6. [ ] T-5279: failing tests on two stackrepos fixtures with readme.shots patched to a stub shooter
7. [ ] T-5279: make() in visuals.py: each figure rendered into a temp folder and copied only when its bytes differ, then place() for --into and check()
8. [ ] T-5279: register sampo visuals in cli.py: one words positional (make or check, else ROOT and make), --cmd, --url, --no-shots, --into, --force and --json
9. [ ] T-5286: a MEASURES entry names its unit and its ledger kinds (the shape a sibling milestone landed first, if one did); the per-day count reads guard_false_refusal events with c.ledger_events over c.all_projects, or the -p project only
10. [ ] T-5286: the unknown-name error and the measure parser help in cli.py name the new measure and give --max in that measure unit; the median-minutes measures are unchanged
11. [ ] T-5314: failing tests with FOREMAN_NOW pinned over a fixture state folder; adopt T-4165 into this child
12. [ ] T-5314: the owner record gains until; set_panic(until=) keeps the never-looser rule; pause_info returns until; panicked() reads an expired pause as lifted and removes the flag once
13. [ ] T-5314: sampo pause on --until TIME (HH:MM local, +NNm or ISO); pause_line names the lift time; the bare sampo pause names owner and lift for the machine pause and each project own
14. [ ] T-5327: failing tests first in plugin/tests/test_measure_generation.py
15. [ ] T-5327: one reader and one MEASURES line in the registry shape T-4336 gives a project reader with its own unit; no registry machinery of its own
16. [ ] T-5670: `sampo bisect --card NAME key=value...` uses a checker card as the pass or fail predicate
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:19Z created
## Follow-ups captured
