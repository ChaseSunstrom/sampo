---
id: T-4322
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4319, T-5236, T-5237, T-5238, T-5239, T-5240, T-5241]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:48Z
parent: T-4234
big_branch: big/T-4322
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6731
---
# Built means used, done means seen
## Raw request
> Milestone m4 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): Built means used, done means seen. Outcome: a check lists every shipped capability with no caller on the default path, and a task whose result the user would look for is done only when it shows on the real surface
## Interpretation
a check lists every shipped capability with no caller on the default path, and a task whose result the user would look for is done only when it shows on the real surface
This milestone is part of T-4234's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4322.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a check lists every shipped capability with no caller on the default path, and a task whose result the user would look for is done only when it shows on the real surface
- [ ] sampo wired lists every public function no verb or hook reaches (T-5016) and every verb that no hook, rule, skill, agent, slash command, monitor, night job or reached code names, as file:line rows
- [ ] a task whose diff adds a public function or verb that sampo wired lists cannot close until it is called on the default path or its log says why (unwired waived)
- [ ] the census runs each night without anyone asking: unwired and never-used capabilities become captures (at most 10 a night, never the same title twice) and doctor warns when the unwired count grew
- [ ] a task whose scope or edits touch a terminal surface (a TUI screen, the pane mod hooks, a statusline) closes only with a green run after its last edit that renders it
- [ ] a task whose scope or edits touch a module that renders a page the user opens (the live page, the Board, the artifact page, the site build) or a path in the project meta surface_paths closes only with a fresh surface run
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4322, then sampo big check T-4322  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-18T21:00:52Z slice: T-5016 sampo wired
- 2026-11-18T21:00:53Z slice: T-5026 seen gate
- 2026-11-19T05:14:49Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:51Z big expand: c1=T-5236, c4=T-5237, c2=T-5238, c3=T-5239, c5=T-5240, c6=T-5241
- 2026-11-19T06:23:16Z expanded by the milestone planner workflow: c1=T-5236 c4=T-5237 c2=T-5238 c3=T-5239 c5=T-5240 c6=T-5241; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6731
## Follow-ups captured
## Design
note: finished, the milestone is one list (sampo outcomes --census) of every shipped capability no default path reaches or uses, a close that refuses to add to it, a night job that files it, a doctor line when it grows, and a close gate that needs a fresh run on whatever surface the task changed (web page, terminal, a page a module or page script renders)
relies on: T-5016 (in flight, lane): sampo wired, plugin/lib/sampo/wired.py scan_full(plugin) -> (rows, skipped), rows {module, name, kind, file, line, callers}: public functions and cmd_ handlers no verb or hook reaches; verbs are seeds there (cli.main is a seed, wired.py scan_full), so a verb itself is never a row
relies on: T-5026 (in flight, lane): concerns.user_facing(p, b) and concerns._paths_gap: a task whose scope or attributed edits are web UI paths (core.ui_paths, terminal rows left out) closes only with a SURFACE_CMDS run after its last UI edit, or a log line surface waived: why
relies on: T-3934 (done): outcomes.census(p, days) and census_captures, sampo outcomes --census --capture (exists, used, effective over 14 days), doctor.check_outcomes; census_captures already caps at limit=10 and skips a title already on the board (plugin/lib/sampo/outcomes.py census_captures), so c3 extends it; census --capture has never run on its own (no Outcome census capture exists, night.NAMES has no census job)
relies on: T-4189 (done): concerns.surface_gaps, a reopened concern surface step needs a surface run
relies on: T-4743 (done): triggers.follow_gaps refuses a close while a line of the task Follow-ups captured section (triggers.FOLLOW) is open; c2 carries a waived row there
relies on: core.task_base(root, b) and core.task_diff(root, base): the task own diff from its focus snapshot or start commit (c2)
interface: wired.scan_full rows gain kind verb, one per cli verb that no default-path text names, at the file:line of its add_parser call (c1); consumers filter rows by kind
decision: the default path is what runs or is read without anyone remembering it: hook and bin scripts and plugin/hooks/hooks.json, the pane mod hooks (mods/*/hooks/*.ts and their hooks.json, which run sampo cpu, fm ui, fm doctor), plugin/rules, skills SKILL.md, routing.json and playbooks, plugin/agents, plugin/commands, plugin/monitors, night.jobs argv, fits.READ_ONLY, and string literals in code the scan already reaches; a verb named as fm VERB counts as sampo VERB (the old name); MASTER.md, docs/ and --help text are reference maps, never callers
interface: wired.safe_gaps(p, b, then=()) -> refusal lines, failing open with a logged error, called beside concerns.safe_gaps in both close paths of plugin/lib/sampo/cli.py (done() and finish) (c2)
decision: the close gate first asks the attributed edits (the ledger touched list concerns._touched_files reads) for a plugin/lib/sampo .py file; only then does it read the task own diff (core.task_base then core.task_diff: added def lines under plugin/lib/sampo, added add_parser verbs in cli.py), and it runs the scan only when that diff adds one, so a task that adds nothing pays neither a diff nor a scan
decision: a waiver is one log line, sampo task log ID "unwired waived: why", the shape of the T-5026 surface waiver; a why that names an open task id appends each waived row as an open line of that task Follow-ups captured section, so its existing follow_gaps refuses that close; the gate never reads every brief at a close
interface: census rows gain kinds function and verb with flag no caller on the default path, read from wired.scan_full, so static and runtime gaps are one list; a census run saves the project state census.json with this and the previous unwired count (c3), which doctor.check_unwired reads without scanning (c6)
decision: nothing on a hook path scans: the scan runs at a close that adds a capability, in the night census job, and by hand
interface: concerns._paths_gap keeps one table of surfaces: web UI paths cleared by SURFACE_CMDS runs (T-5026), terminal paths (core._need_tui rows plus plugin/lib/sampo/watch.py, the curses dashboard that core._UI_TUI misses) cleared by a render run as core._need_tui defines it (c4), page builders, page scripts and meta surface_paths globs cleared by SURFACE_CMDS runs (c5); each counts only runs after the file last edit
decision: whether the user would look at a file is decided from paths (core.ui_paths, the terminal and renderer tables, meta surface_paths), never from title words
note: the renderer table (c5) holds Sampo own page builders and page scripts, each only where the file exists in the project: plugin/lib/sampo/live.py, board.py, page.py, panels.py, stories.py, site/pages.py, site/build.py, and the scripts plugin/web/**/*.js and site/*.js; core.ui_paths takes no .js (design.EXTS, core._UI_MORE), so an edit to plugin/web/live/live.js, board.js, charts.js or theme.js is ungated under T-5026 alone
note: T-4160 (captured FIX) asks that a user-visible fix close only with a fresh artifact of the real surface: T-5026, c4 and c5 deliver that clause; its reopen-on-complaint clause is T-4189 (done); T-4913 (active) is a show-it skill, not a gate
note: c3 and c6 share outcomes.py, night.py and doctor.py with lanes T-3951 (outcomes.py +84), T-3265 (night.py +49 -12) and T-5039 (doctor.py +49): additive edits, not rewrites; T-4319 children touch cli.py, not concerns.py
note: review 2026-11-19: c3 split into c3 (census and night job) and c6 (doctor warning) to stay within 3 files; c1 default path gains the pane mod hooks and fm VERB; c4 gains watch.py; c5 gains page scripts; c2 asks the ledger before it diffs
## Breakdown
[c1] sampo wired lists the verbs no default path names
tier: M
files: plugin/lib/sampo/wired.py, plugin/tests/test_wired_verbs.py
covers: 2
criterion: a verb that no hook (plugin hooks or the pane mod hooks), rule, skill, playbook, agent, command, monitor, night job or reached code names is a kind verb row at its add_parser line; a verb named by any of them, as sampo VERB or fm VERB, is not a row, and one named only in MASTER.md, docs/ or --help text is :: python3 plugin/tests/run.py test_wired_verbs
step: write failing test_wired_verbs on a temp plugin tree: one verb named by a rule, one by a plugin hook, one as fm VERB by a mods/x/hooks .ts file, one by a reached string literal, one named only in MASTER.md
step: wired.py: collect verbs from the cli.py add_parser calls and the default-path texts, add kind verb rows to scan_full and render

[c2] A close that adds an unwired function or verb is refused
tier: M
files: plugin/lib/sampo/wired.py, plugin/lib/sampo/cli.py, plugin/tests/test_wired_gate.py
after: c1
covers: 3
criterion: finish and done refuse a task whose diff adds a public function or verb that wired lists, naming file:line and the waiver; it closes once a verb or hook reaches it or the log holds unwired waived, a waiver naming an open task leaves an open follow-up line on that task, and a task whose diff adds no def never scans :: python3 plugin/tests/run.py test_wired_gate
step: write failing test_wired_gate on a temp project: unwired def refused, wired def closes, waived closes, a waiver naming an open task appends a follow-up that task close then needs settled, no added def means no scan
step: wired.safe_gaps reads core.task_base and core.task_diff for added defs and add_parser verbs, then scan_full, failing open; call it beside concerns.safe_gaps in cli.py done() and finish

[c3] The census holds the unwired list and runs each night
tier: M
files: plugin/lib/sampo/outcomes.py, plugin/lib/sampo/night.py, plugin/tests/test_census_night.py
after: c1
covers: 4
criterion: census rows include wired functions and verbs, night.jobs runs outcomes --census --capture, captures stay at 10 a run and never repeat a title (a done or dropped capture included), and each run saves census.json with this and the previous unwired count :: python3 plugin/tests/run.py test_census_night
step: write failing test_census_night on a temp project with a stubbed scan and the local-model probes of night.jobs stubbed (no model call)
step: outcomes.census folds wired rows and saves census.json; night.jobs and NAMES gain the census job

[c6] Doctor warns when the unwired count grew
tier: S
files: plugin/lib/sampo/doctor.py, plugin/tests/test_census_doctor.py
after: c3
covers: 4
criterion: doctor.check_unwired reads census.json without scanning: WARN naming the growth and sampo wired when the latest unwired count is above the previous one, PASS when it is equal or lower or no census ran yet :: python3 plugin/tests/run.py test_census_doctor
step: write failing test_census_doctor on a temp project: a grown count warns, an equal or lower count and a missing census.json pass, wired.scan_full is never called
step: doctor.check_unwired beside check_outcomes, run where doctor runs its project checks

[c4] Terminal surfaces close only with a render run
tier: M
files: plugin/lib/sampo/concerns.py, plugin/tests/test_seen_terminal.py
covers: 5
criterion: a task whose scope or edits touch a TUI screen, a mods hook, a statusline or plugin/lib/sampo/watch.py is refused at close until a green run after its last edit renders that file (the core._need_tui rule: a run naming the file stem, claude plugin test for a mod hook), and a surface waiver still closes it :: python3 plugin/tests/run.py test_seen_terminal
step: write failing test_seen_terminal: a mods hook edit with unit runs only is refused, claude plugin test after the edit closes it, a run before the edit does not count, a watch.py edit closes with sampo watch --once after it
step: concerns.py: user_facing keeps terminal paths and watch.py, _paths_gap clears them with the core._need_tui render rule

[c5] Modules and scripts that render a page count as what the user looks at
tier: S
files: plugin/lib/sampo/concerns.py, plugin/tests/test_seen_render.py
after: c4
covers: 6
criterion: a task whose edits touch a page builder in the renderer table, a page script (plugin/web/**/*.js, site/*.js) or a meta surface_paths glob needs a SURFACE_CMDS run after its last edit to close, and a module outside the table is not gated :: python3 plugin/tests/run.py test_seen_render
step: write failing test_seen_render: a board.py edit with unit runs only is refused, curl after the edit closes it, a plugin/web/live/live.js edit is gated, a core.py edit is not gated, a surface_paths glob is gated
step: concerns.py: the renderer table, the page-script globs and meta surface_paths join user_facing
## Integration
criterion: wired rows (functions and verbs) feed the close gate, the nightly census and the doctor warning, and the surface gate covers web UI, terminal surfaces, page builders and page scripts together :: python3 plugin/tests/run.py test_wired test_wired_verbs test_wired_gate test_census_night test_census_doctor test_concerns_seen test_seen_terminal test_seen_render
covers: 1
## Children
c1 → T-5236  sampo wired lists the verbs no default path names  (block 766cd0d4)
c4 → T-5237  Terminal surfaces close only with a render run  (block 1d65d8e5)
c2 → T-5238  A close that adds an unwired function or verb is refused  (block 998b9c13)
c3 → T-5239  The census holds the unwired list and runs each night  (block 90c92c92)
c5 → T-5240  Modules and scripts that render a page count as what the us…  (block d4e8276f)
c6 → T-5241  Doctor warns when the unwired count grew  (block a75f03a4)
