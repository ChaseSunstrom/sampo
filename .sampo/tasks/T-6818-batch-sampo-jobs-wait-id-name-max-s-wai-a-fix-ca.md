---
id: T-6818
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/cards, plugin/cards/_lib/cardkit.py, plugin/cards/py-callers, plugin/lib/sampo/change.py, plugin/lib/sampo/jobsreg.py, plugin/lib/sampo/map.py, plugin/lib/sampo/movemod.py]
depends_on: []
source: user
created: 2026-11-26T01:51:35Z
updated: 2026-12-03T12:50:53Z
asked: derived
batch: [T-5659, T-5660, T-5662, T-5664, T-5666, T-5667, T-5672]
planned_by: run-plan
rival_at: 2026-12-02T16:39:02Z
rival_split: true
---
# Batch: `sampo jobs wait ID|NAME [--max S]` wai…; A fix card named for the diagnostic, `d…; `sampo module new NAME "summ…
## Raw request
> T-5659: FEATURE: `sampo jobs wait ID|NAME [--max S]` waits for a registered background job and prints elapsed against typical plus the last log lines, in one call @plugin/lib/sampo/jobsreg.py
> CONTEXT: (C53, saving 4) sampo repeats --sequences --days 14 lists four pgrep or nice then `timeout N tail --pid` chains (66x, 66x, 63x, 37x: 232 runs, 501 calls saved by its own count); sampo jobs has only ls, add, end (jobsreg.py:177) and plugin/macros holds one routine (sweep-lanes.json, macros.py:1), so each by-hand wait stays a three-call chain. Tier hint: S.
> DONE-WHEN: a job added with --pid and --log is waited on in one call that returns when the pid exits, or at --max naming the elapsed time, with the last 10 log lines :: python3 plugin/tests/run.py test_jobsreg -k wait
> DONE-WHEN: the verb's help lists wait :: sampo jobs --help | grep -q wait
> T-5660: FEATURE: A fix card named for the diagnostic, `diag-unused-import`, removes the imports a linter flags from a path in one checked call @plugin/cards
> CONTEXT: (C48, saving 4) only one fix card ships (plugin/cards/py-none-guard); the read card py-unused-imports lists the diagnostic but nothing applies it, so the lead still runs read error, read file, edit; cardmine mines four sources and none reads compiler or linter output (cardmine.py:1-22); no profiler reader exists in plugin/lib/sampo. Profiler readers are left out (SKIP below). Tier hint: S.
> DONE-WHEN: `sampo card call diag-unused-import path=FILE` deletes exactly the imports py-unused-imports lists and leaves the file compiling :: python3 plugin/tests/run.py test_callcards -k diag_unused_import
> DONE-WHEN: the card passes its own tests.json :: sampo card test diag-unused-import
> SKIP: profiler-reader cards and the compiler-output flywheel
> T-5662: FEATURE: `sampo module new NAME "summary"` writes the module, its fm shim, its MASTER.md bullet and its docs/map line in one call, so the docs-shape classes stay green by construction @plugin/lib/sampo/movemod.py
> CONTEXT: (C46, saving 3) trunk went red on repo-shape gaps again and again (T-5470, T-5506, T-5545, T-5064); the rule reaches builders only as brief text (lanes.py:2471); REPO_SHAPE (core.py:7162) runs after the fact; sampo new has no module template and sampo move only renames (movemod.py). A card cannot do it (repo is 9,732 files against callcards.py:51 MAX_FILES). Tier hint: M.
> DONE-WHEN: a scaffolded module in a scratch copy leaves test_docs and test_left_out green :: python3 plugin/tests/run.py test_module_new -k keeps_shape_green
> DONE-WHEN: the scaffold names the shim, the MASTER bullet and the map line it wrote, one line each :: python3 plugin/tests/run.py test_module_new -k reports_files
> T-5664: FEATURE: `sampo audit scan` and `audit prep` list findings of the authored read cards that match the changed files (md-broken-anchors, json-duplicate-keys, svg-audit, py-unused-imports and the rest) inside the same bounded pre-audit block @plugin/lib/sampo/map.py
> CONTEXT: (C51, saving 3) 36 authored cards (34 read) sit in state/callcards/cards and no gate or audit references callcards; map.pre_audit (map.py:1000) is the one mechanical block both verbs print (cli.py:8383, :8527); steer checks already run at night (core.py:7484); sampo ask cannot be resolved from steers (cli.py:5682: the user's own reply grants), decisions with a default go through sampo decide --ask. Tier hint: M.
> DONE-WHEN: a diff adding a markdown file with a broken anchor makes `sampo audit scan` print one md-broken-anchors line with file and line, and exit 1 :: python3 plugin/tests/run.py test_audit -k card_findings
> DONE-WHEN: cards run only on changed files and a clean diff prints no card line :: python3 plugin/tests/run.py test_audit -k card_findings_bounded
> T-5666: FEATURE: A `py-sinks` read card lists dangerous-sink calls in a Python file with line, sink and the argument's kind, using stdlib ast so it runs where tree-sitter is absent @plugin/cards
> CONTEXT: (C50, saving 3) sampo find's rule rung needs tree_sitter, which is not installed here (find.py:1013-1020 skips it) and ships four rules plus one regex SQL check (find.py:343, plugin/lib/ladder_rules); the sink list exists only as a trigger regex (core.py:9276); secrets are covered (secrets.py:52, :66) and injection only for web and MCP results (hooks.py:5253, :5307-5310). Tier hint: S.
> DONE-WHEN: `sampo card call py-sinks path=FILE` returns each shell=True, os.system, eval or exec, pickle.loads, yaml.load without a safe loader, verify=False and md5 or sha1 call with its line :: python3 plugin/tests/run.py test_callcards -k py_sinks
> DONE-WHEN: its own tests.json pass :: sampo card test py-sinks
> T-5667: FEATURE: `sampo rewrite OLD NEW --lanes K` splits the files to change into K disjoint groups and opens one task and lane per group @plugin/lib/sampo/change.py
> CONTEXT: (C47, saving 3) footprint scheduling is built from diffs and task scope (lane_overlap.py:1-25, lanes.py:831 and :2933, kickoff.py:180-260) but a mechanical change is one tree-wide edit (change.py:202 cmd_rewrite, sub, codemod), no lane code reads a card's files or creates (callcards.py:550), and calls.jsonl keeps no inputs (callcards.py:1211). Tier hint: M.
> DONE-WHEN: with --lanes 3 on a rename across nine files, three tasks are created whose scopes do not overlap and together cover every file :: python3 plugin/tests/run.py test_rewrite_lanes -k disjoint_cover
> T-5672: FEATURE: Read cards return what they searched (files scanned and a canary name found), so an empty answer is accepted in one call @plugin/cards/_lib/cardkit.py @plugin/cards/py-callers
> CONTEXT: (C49, saving 2) py-callers returns only definitions, calls, imports and references (plugin/cards/py-callers/gen.py:7-12), so "no callers" cannot be told from "searched nothing" and the lead re-greps to confirm; repro-first, adversary and pre-mortem exist (hooks.py:3672, core.py:4301 and :4984, second.py:20, modmutate.py:1). Tier hint: S.
> DONE-WHEN: py-callers on a name nothing uses returns the scanned file count and empty lists :: python3 plugin/tests/run.py test_callcards -k read_cards_report_scope
## Interpretation
Reading 1: do T-5659, T-5660, T-5662, T-5664, T-5666, T-5667, T-5672 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6818. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5659: a job added with --pid and --log is waited on in one call that returns when the pid exits, or at --max naming the elapsed time, with the last 10 log lines — verify with `python3 plugin/tests/run.py test_jobsreg -k wait`
- [ ] T-5659: the verb's help lists wait — verify with `sampo jobs --help | grep -q wait`
- [ ] T-5660: `sampo card call diag-unused-import path=FILE` deletes exactly the imports py-unused-imports lists and leaves the file compiling — verify with `python3 plugin/tests/run.py test_callcards -k diag_unused_import`
- [ ] T-5660: the card passes its own tests.json — verify with `sampo card test diag-unused-import`
- [ ] T-5662: a scaffolded module in a scratch copy leaves test_docs and test_left_out green — verify with `python3 plugin/tests/run.py test_module_new -k keeps_shape_green`
- [ ] T-5662: the scaffold names the shim, the MASTER bullet and the map line it wrote, one line each — verify with `python3 plugin/tests/run.py test_module_new -k reports_files`
- [ ] T-5664: a diff adding a markdown file with a broken anchor makes `sampo audit scan` print one md-broken-anchors line with file and line, and exit 1 — verify with `python3 plugin/tests/run.py test_audit -k card_findings`
- [ ] T-5664: cards run only on changed files and a clean diff prints no card line — verify with `python3 plugin/tests/run.py test_audit -k card_findings_bounded`
- [ ] T-5666: `sampo card call py-sinks path=FILE` returns each shell=True, os.system, eval or exec, pickle.loads, yaml.load without a safe loader, verify=False and md5 or sha1 call with its line — verify with `python3 plugin/tests/run.py test_callcards -k py_sinks`
- [ ] T-5666: its own tests.json pass — verify with `sampo card test py-sinks`
- [ ] T-5667: with --lanes 3 on a rename across nine files, three tasks are created whose scopes do not overlap and together cover every file — verify with `python3 plugin/tests/run.py test_rewrite_lanes -k disjoint_cover`
- [ ] T-5672: py-callers on a name nothing uses returns the scanned file count and empty lists — verify with `python3 plugin/tests/run.py test_callcards -k read_cards_report_scope`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build each member in the module that owns it, reusing its fixtures and runner: jobsreg.py for wait, callcards for the diag and py-sinks cards, movemod.py for module new, audit for card findings, rewrite for lanes, and the read-card report for scope; fails if: a member's owner has no fixture for its case; then add the minimal fixture in that module. 2. do less: ship T-5659 and T-5660 only (the two with the largest saved-call counts, saving 4 each) and defer T-5662, T-5664, T-5666, T-5667 and T-5672 to their own tasks; fails if: the deferred members keep the hand-run chains the brief names as the cost; likely outcome: two close and five stay open. 3. do more: one card runtime that generates every read and fix card from one template; fails if: a template change touches all shipped cards at once, which trips the card tests for every card; likely outcome: a diff too large to review in one lane. Choice 1 (65%): each member's owner already has tests and fixtures, so the members stay independent and small; the do-less option is the fallback if the batch's gate fails.
## Risks and rollback
What fails if the change is wrong: the wait verb could report a pid as exited too early or hang past --max; diag-unused-import could delete an import the linter does not list, so the file stops compiling; the module scaffold could leave test_docs or test_left_out red on trunk; the py-sinks card could flood audit scan with false findings and block lands; disjoint rewrite lanes could overlap and clobber each other's edits. Undo: revert the batch commit; each member sits in its own module, so one member can be reverted alone by removing its -k tests and its code, and a wrong card can be removed from plugin/cards, which also removes its scan line.
## Execution prompt
## Steps
1. [ ] T-5659: `sampo jobs wait ID|NAME [--max S]` waits for a registered background job and prints…  <- CURRENT
2. [ ] T-5660: A fix card named for the diagnostic, `diag-unused-import`, removes the imports a linter…
3. [ ] T-5662: `sampo module new NAME "summary"` writes the module, its fm shim, its MASTER.md bullet…
4. [ ] T-5664: `sampo audit scan` and `audit prep` list findings of the authored read cards that match…
5. [ ] T-5666: A `py-sinks` read card lists dangerous-sink calls in a Python file with line, sink and…
6. [ ] T-5667: `sampo rewrite OLD NEW --lanes K` splits the files to change into K disjoint groups and…
7. [ ] T-5672: Read cards return what they searched (files scanned and a canary name found), so an…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:35Z created
- 2026-12-02T16:36:43Z planning pass: wrote approach, risks from one model call
- 2026-12-02T17:22:22Z planning pass: wrote dissent from one model call
- 2026-12-03T12:50:53Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] FEATURE: wire the visual-variety layer (plugin/cards/_lib/variety.py pick/writer/judge) into the producers: art cards get their memory by slot (the jail reads only the card), panels and the rest take pick() at their renderer (f-46e2a522 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Batch of independent feature tickets (likeliest).** Build T-5659, T-5660, T-5662, T-5664 and T-5666, each to its own DONE-WHEN command. T-5666 is cut off mid-CONTEXT, so its scope comes only from its title and the `py-sinks` card name.
- **Only the leading ticket is live.** Implement `sampo jobs wait` (T-5659, `plugin/lib/sampo/jobsreg.py`) and treat the others as queue context, since the Tier hints differ (S and M).
- **T-5666 is underspecified.** Its CONTEXT and DONE-WHEN are missing, so the right move is to build the other four and ask about it, rather than invent a sink list and "argument kind" taxonomy.
- **Shared plumbing.** T-5660, T-5664 and T-5666 all hang off callcards, so one reading is to build a common "run card on file, parse findings" helper first. That adds scope no ticket asked for.
Approaches:
- **T-5659:** add a `wait` verb beside `ls`/`add`/`end` (`jobsreg.py:177`) and register it in the `cli.py` jobs dispatch and help. Resolve ID|NAME from the registry, then poll the pid with `os.kill(pid, 0)` or `/proc/<pid>` until it exits or `--max` passes. Print elapsed against the job's typical tim…
- **T-5660:** create `plugin/cards/diag-unused-import` with a `tests.json`, reusing the `py-unused-imports` listing logic. Rewrite the file via `ast` node line ranges, trimming `from x import a, b` to the used names. Re-run `ast.parse` before writing so the file still compiles.
- **T-5662:** add a `new` subcommand in `movemod.py` that writes the module, its fm shim, its `MASTER.md` bullet and its `docs/map` line, printing one line per file written. Derive the formats from what `REPO_SHAPE` (`core.py:7162`) checks. Test it in a scratch copy.
- **T-5664:** extend `map.pre_audit` (`map.py:1000`) to run the read cards from `state/callcards/cards` only over changed files and emit one line per finding. Have `audit scan` (`cli.py:8383`) exit 1 on findings while `audit prep` (`cli.py:8527`) only prints them.
Failure modes:
- **T-5659:** a pid that isn't a child of the CLI can't use `waitpid`, and a reused or zombie pid looks alive to `os.kill(pid, 0)`. Reading the last 10 lines of a large or missing `--log` can be slow or crash. `--max` must return a distinct, documented exit code and name the elapsed time.
- **T-5660:** `__init__.py` re-exports, `__future__` imports, imports with side effects, and multi-line parenthesised or aliased imports are easy to mangle. A removal that leaves an empty `try:` or `if TYPE_CHECKING:` body stops the file compiling, so the pre-write `ast.parse` has to catch it. The ca…
- **T-5662:** the scaffold hard-codes the `MASTER.md` and `docs/map` line formats and ordering, so it drifts from what `test_docs` and `test_left_out` check. Copying a 9.7k-file repo for the scratch test is slow, and `callcards.py:51` `MAX_FILES` blocks the card route, so the code has to live in `mov…
- **T-5664:** exit 1 in the shared `pre_audit` block would also fail `audit prep` unless the exit is kept in the `scan` verb. A markdown card on a changed file whose link target is also changed can raise false anchors. "Changed files" needs a defined base (staged, working tree or branch diff), or a c…
## Dissent
- [x] rival reading: **Batch of independent feature tickets (likeliest).** Build T-5659, T-5660, T-5662, T-5664 and T-5666, each to its own DONE-WHEN command. T-5666 is cut off mid-CONTEXT, so its scope comes only from its title and the `py-sinks` card name. — answered: adopted: the batch reading is taken, with each of the five independent members built to its own DONE-WHEN command, for: rival reading: Batch of independent feature tickets (likeliest). Build T-5659, …
- [x] rival reading: **Only the leading ticket is live.** Implement `sampo jobs wait` (T-5659, `plugin/lib/sampo/jobsreg.py`) and treat the others as queue context, since the Tier hints differ (S and M). — answered: rejected: the batch was filed to close together, each member has its own DONE-WHEN, and the Tier hints (S and M) are not a reason to skip the rest, for: rival reading: Only the leading ticket is live…
- [x] rival reading: **T-5666 is underspecified.** Its CONTEXT and DONE-WHEN are missing, so the right move is to build the other four and ask about it, rather than invent a sink list and "argument kind" taxonomy. — answered: rejected: the T-5666 criteria name the sink list and its tests.json gate, so the member is specified enough to build; the truncated CONTEXT is noted but not a reason to stop, for: rival reading: T-56…
- [x] rival reading: **Shared plumbing.** T-5660, T-5664 and T-5666 all hang off callcards, so one reading is to build a common "run card on file, parse findings" helper first. That adds scope no ticket asked for. — answered: rejected: the approach reuses the owning modules (jobsreg, callcards, audit, movemod), and a shared helper would add scope no ticket asked for, for: rival reading: Shared plumbing. T-5660, T-5664 and…
- [x] rival approach: **T-5659:** add a `wait` verb beside `ls`/`add`/`end` (`jobsreg.py:177`) and register it in the `cli.py` jobs dispatch and help. Resolve ID|NAME from the registry, then poll the pid with `os.kill(pid, 0)` or `/proc/<pid>` until it exits or `--max` passes. Print elapsed against the job's typical tim… — answered: adopted: wait is added beside ls, add and end in jobsreg.py and registered in the cli.py jobs dispatch and help, polling the pid until it exits or --max passes, for: rival approach: T-5659: add a wai…
- [x] rival approach: **T-5660:** create `plugin/cards/diag-unused-import` with a `tests.json`, reusing the `py-unused-imports` listing logic. Rewrite the file via `ast` node line ranges, trimming `from x import a, b` to the used names. Re-run `ast.parse` before writing so the file still compiles. — answered: adopted: diag-unused-import ships with its tests.json, reuses the py-unused-imports listing, trims imports by ast line range, and runs ast.parse on the result before writing so the file still compile…
- [x] rival approach: **T-5664:** extend `map.pre_audit` (`map.py:1000`) to run the read cards from `state/callcards/cards` only over changed files and emit one line per finding. Have `audit scan` (`cli.py:8383`) exit 1 on findings while `audit prep` (`cli.py:8527`) only prints them. — answered: adopted: map.pre_audit runs the read cards over changed files only, audit scan prints one line per finding and exits 1, and audit prep only prints, as the T-5664 criteria require, for: rival approach…
