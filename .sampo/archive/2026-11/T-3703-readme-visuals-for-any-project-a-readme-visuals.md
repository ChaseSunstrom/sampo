---
id: T-3703
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:27:33Z
updated: 2026-11-08T19:00:26Z
rival_at: 2026-11-07T19:36:42Z
rival_split: true
base: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
base_tree: 0d24a5cea87ace41937f90bf6075bc027f031243
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T19:36:59Z
plan0_scope: []
inferred_deps: [T-3662]
inferred_why: T-3662: README figures use the panel card skills
lane_stop: merged 2026-11-08T01:59:53Z
lane_verified: e956de97155e65bb7da9c7f305af82e27bfe1b94
verified: strong
unproven: [docs]
---
# README visuals for any project: a readme-visuals skill and sampo readme (plan the figures from the repo; shots: start the app and screenshot its real screens at desktop and phone, dark and light, privacy-scanned; diagram: architecture and flow diagrams as dark/light SVG in the project's look or the Board look; check: every image exists, has alt text, pairs and size budgets hold, SVG text has no private strings), so a README gets drawings and real app screenshots without being asked
## Raw request
> README visuals for any project: a readme-visuals skill and sampo readme (plan the figures from the repo; shots: start the app and screenshot its real screens at desktop and phone, dark and light, privacy-scanned; diagram: architecture and flow diagrams as dark/light SVG in the project's look or the Board look; check: every image exists, has alt text, pairs and size budgets hold, SVG text has no private strings), so a README gets drawings and real app screenshots without being asked
## Interpretation
Reading 1 (chosen): build it for any project. A model-invocable readme-visuals skill a session reaches for on its own (its description, a prompt note on README words, an edit note on a README with no image) plus a sampo readme verb doing the mechanical work (plan, shots, diagram, check), so every repo Sampo works in gets real screenshots and dark/light SVG drawings in its README. Reading 2 (ruled out): improve Sampo's own README figures (demo/readme_figures.py, site/assets/diagrams). Ruled out: the user asked for skills to create READMEs with visuals and screenshots of apps, plural and general, and Sampo's own figures already exist (T-3247, T-3248).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo readme plan finds a web app's page routes (Flask/FastAPI decorators, hash routes, page files), its API routes and CLI commands, and proposes figures with kind, what and where — verify with `nice -n 19 python3 plugin/tests/run.py test_readme.`
- [x] sampo readme shots starts --cmd, waits until ready, shoots each route at 1440x900 and 390x844 in light and dark (one shot when the app has no dark scheme), writes PNGs under docs/assets/screens/, prints picture snippets, stops the app, and refuses a page showing a planted private string, naming its kind — verify with `nice -n 19 python3 plugin/tests/run.py test_readme.`
- [x] sampo readme diagram SPEC.json writes NAME-dark.svg and NAME-light.svg laid out deterministically in the repo's tokens or the Board tokens, and both pass works check's source gates (and the rendered gates where a Chromium is here) — verify with `nice -n 19 python3 plugin/tests/run.py test_readme.`
- [x] sampo readme check flags a missing image, a missing alt, a missing dark/light pair, a picture with no img fallback, an oversize image and private text in an SVG; a clean README passes — verify with `nice -n 19 python3 plugin/tests/run.py test_readme.`
- [x] the readme-visuals skill is model-invocable, links write-docs, names only real verbs, ranks first for its plain requests and fits the listing; README words in a prompt and a first edit of an imageless README name it — verify with `nice -n 19 python3 plugin/tests/run.py test_docs test_skillroute test_readme.Routing`
- [x] the verb is registered with its own help position, the fmreadme shim is the exact T-2742 form, and the CLI suites stay green — verify with `nice -n 19 python3 plugin/tests/run.py test_cli test_rename_aliases`
## Non-goals
No T-3662 calling cards (a seam only: diagram panels draw through one panel() function). No OCR of screenshots. No installing an optimiser: oxipng/optipng used only when already on PATH, else a zlib-9 re-encode. No login flows for apps behind sign-in.
## Approach (options → choice → why)
1. Shots: (a) reuse shot.Browser + shot.load + emulate in-process, one browser for every view: fast, reuses T-3296's browser code; fails if a page never fires load (LOAD_S cap, then shot as it stood). (b) shell out to sampo shot per view: likely outcome a browser per call and no page text for the privacy scan. (c) Playwright via smoke_web.cjs: fails if the project has no node and playwright, which most lack. Choice (a).
2. Diagram: (a) layered layout (longest-path ranks; groups as numbered Board panels ranked as units; one barycentre sweep; monospace text widths): likely outcome deterministic and crisp; fails if a spec has many crossing edges (readable, not optimal). (b) graphviz dot: fails: not installed, and nothing is installed. (c) coordinates in the spec: fails the brief (no hand layout). Choice (a).
3. Privacy: (a) reuse core.secret_kinds, has_private, _HOMES, _IPV4 and profile._EMAIL, _DOMAIN, _logins, narrowed for screens (loopback IPs and RFC 2606 example.com/org/net addresses pass; internal TLDs .home .lan .local .internal .test refuse): likely outcome real leaks refused, demo data passes; fails if an app shows a real public domain the user deems private and it isn't in sampo private. (b) profile.leaks as is: fails on every public domain an app shows (a footer link), so most shots would be refused. Choice (a).
4. Tokens: (a) DESIGN.md ## Tokens or tokens.json via design.read_design, else the repo's CSS custom properties via design.extract, roles via design.token_roles, missing roles derived from bg and text, else the Board tokens: likely outcome a diagram in the project's own colours; fails if a project names its tokens in words token_roles doesn't know (falls back to Board, still valid). (b) Board tokens only: likely outcome every project's diagrams look like Sampo's, against the brief.
5. Routing: (a) routing.json readme_words + SKILL_FOR['readme'] for the prompt note, plus a PreToolUse note when a task first edits a README with no image: likely outcome sessions reach the skill unprompted; fails if a README is written without the word README in the prompt and already has an image (then the description alone routes). (b) the skill description only: fails the user's bar when a README is a side step of another task.
6. Do less: the skill alone, pointing at sampo shot and hand-drawn SVGs. Likely outcome: every session hand-draws diagrams and forgets the privacy scan and the pairs; the brief asks for the verb. Ruled out.
Choice 1 (80%): the (a) of each of 1-5.
## Risks and rollback
Listing budget: the skill listing is at 2185/2200; a new job skill needs about 110 chars, so the cap rises to 2300 (precedent T-1700/T-2072). The privacy scan reads page text only (not pixels): a private string drawn into a canvas or image passes; said in the skill. Dark detection by comparing the two shots: an animated page without a dark scheme keeps two near-identical shots. Rollback: revert the commit; the verb, skill and notes are additive.
Blast radius (sampo graph blast): unknown, no co-change history for demo/readme_figures.py.
## Execution prompt
## Steps
1. [x] red tests: test_readme (plan routes, shots refuse a private page, diagram dark/light passes works, check findings) and the skill/routing tests
2. [x] sampo readme verb: readme.py (plan, shots, diagram, check), the fmreadme shim, the CLI registration
3. [x] readme-visuals skill, routing.json readme_words, SKILL_FOR readme, the prompt and edit notes, write-docs link
4. [x] end to end on a scratch copy of a real web app: plan, shots, diagram, check
5. [x] docs: MASTER's module bullet and its docs/map shard line; the CHANGELOG line goes in the report for the close
## Resume here
## Docs impact
MASTER.md, docs/map/files-lib-3.md, plugin/skills/readme-visuals/SKILL.md (new), plugin/skills/write-docs/SKILL.md
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_readme` → ✗ exit 1 · Ran 11 tests in 188.2s (5 jobs, 16 at a time; slowest: Rendered 176s, Check 3s, Tables 1s); 6 more green in the cache / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree f742b05d674a] [world 2f1906870a] (2026-11-07T19:43:45Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_readme. test_cli test_rename_aliases` → exit 0 · Ran 199 tests in 20.0s (57 jobs, 16 at a time; slowest: TaskLifecycle 18s, Shots 12s, Checks 11s) / OK [ran] [tree 0eab15a18a99] [world 2f1906870a] (2026-11-07T20:08:50Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py test_docs test_skillroute test_readme.Routing test_core.Stages test_playbook_machinery.Verbs test_hooks.UserPromptSubmit test_hooks.DesignNudge` → exit 0 · Ran 156 tests in 28.2s (33 jobs, 16 at a time; slowest: Fences 19s, UserPromptSubmit 8s, DocsProof 3s); 35 more green in the cache / OK [ran] [tree 0eab15a18a99] [world 2f1906870a] (2026-11-07T20:09:28Z)
- (step 4) `nice -n 19 sampo works check --type figure /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3703-yeerr/docs/assets/diagrams/architecture-dark.svg /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3703-yeerr/docs/assets/diagrams/architecture-light.svg` → exit 0 · - unique: a figure: told apart by its text (bar > 4 of 576 cells off by > 96/255 from every earlier work that passed) / 2 of 2 works passed [ran] [tree 77de08a4bd9b] [world 2f1906870a] (2026-11-07T20:10:20Z)
- (step 5) `nice -n 19 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 56 tests in 59.7s (18 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 7s, Site 4s); 93 more green in the cache / OK [ran] [tree 77de08a4bd9b] [world 2f1906870a] (2026-11-07T20:11:30Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_readme. test_cli test_rename_aliases` → exit 0 · Ran 93 tests in 233.1s (83 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 19s, Shots 12s, Diagram.test_both_pass_works_check_rendered 5s); 119 more green in [ran] [tree 7aba6eb52578] [world 2f1906870a] (2026-11-07T20:17:31Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py test_docs test_skillroute test_readme.Routing test_core.Stages test_playbook_machinery.Verbs test_hooks.UserPromptSubmit test_hooks.DesignNudge` → exit 0 · Ran 90 tests in 104.8s (40 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 13s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s, Fences.test_fm [ran] [tree 7aba6eb52578] [world 2f1906870a] (2026-11-07T20:19:20Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_readme.` → exit 0 · Ran 12 tests in 156.3s (8 jobs, 16 at a time; slowest: Shots 14s, Diagram.test_both_pass_works_check_rendered 12s, Check 1s); 2 more green in the cache / OK [ran] [tree 7aba6eb52578] [world 2f1906870a] (2026-11-07T20:22:02Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_left_out test_core -k LeftOut -k LazyPatterns` → ✗ exit 1 · Ran 6 tests in 67.4s (2 jobs, 16 at a time; slowest: LeftOut 0s, LazyPatterns 0s) / FAILED (2 classes: test_core.LazyPatterns, test_left_out.LeftOut) [ran] [tree 45cfbfae5210] [world 3c28630d6b] (2026-11-08T00:32:33Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_left_out test_core -k LeftOut -k LazyPatterns` → exit 0 · Ran 6 tests in 16.4s (2 jobs, 16 at a time; slowest: LazyPatterns 0s, LeftOut 0s) / OK [ran] [tree 858dbe99db59] [world 3c28630d6b] (2026-11-08T00:33:55Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_readme. test_cli test_rename_aliases test_skillroute test_docs` → exit 0 · Ran 222 tests in 66.1s (170 jobs, 16 at a time; slowest: Shots 12s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 6s); 151 more [ran] [tree 858dbe99db59] [world 3c28630d6b] (2026-11-08T00:35:02Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_hooks.UserPromptSubmit test_hooks.DesignNudge test_core.Stages test_playbook_machinery.Verbs test_readme.Routing` → exit 0 · Ran 27 tests in 21.7s (3 jobs, 16 at a time; slowest: UserPromptSubmit 11s, DesignNudge 2s, Verbs 1s); 11 more green in the cache / OK [ran] [tree 858dbe99db59] [world 3c28630d6b] (2026-11-08T00:35:28Z)
- (audit intent) `read the landed diff (13 files) against the request: readme.py implements plan/shots/diagram/check behind the sampo readme verb in cli.py, the readme-visuals skill and routing.json readme_words route README requests to it, hooks.py adds a one-time nudge on a README with no image, write-docs SKILL.md points at it; rival reading (check-only gate) was rejected in the brief and the diff covers all four phases with test_readme (275 lines)` → no issues [tree 281b9f00f686] (2026-11-08T04:25:48Z)
- (audit adversary) `read readme.py App/shots/check: --cmd runs through a shell but is the caller's own command line, run in the repo with stdin closed, its own process group, stopped by killpg TERM then KILL; the app's output shown back passes c.redact and is cut to 400 chars; a screenshot is refused when the page text holds a private string and nothing of that route is written; stale-file removal skips symlinks; diagram specs are checked for private text and svg text is escaped; check flags private SVG text; the hook nudge reads only regular files inside the project` → no issues [tree 281b9f00f686] (2026-11-08T04:25:48Z)
- (audit edge) `read shots/_route/check: a missing app URL times out with the app's last output, a page identical in light and dark writes one file instead of a pair, no dark scheme handled, a route with a hash path, a README not yet written (no image) handled in the hook, empty routing words give no pattern, optimise() falls back when the PNG tool is missing (OSError caught), and the lesson in the brief records the animated-SVG and JS-vs-Python route pattern traps found in testing` → no issues [tree 281b9f00f686] (2026-11-08T04:25:49Z)
- (audit operator) `read cli.py help text and tier, the hook note (named once per task via _card_mark, never blocks, name test before any file read so the hook stays cheap), shots needs a headless browser and says why when absent, output goes to docs/assets/screens and docs/assets/diagrams with <picture> snippets printed, and MASTER.md plus docs/map/files-lib-3.md list the module` → no issues [tree 281b9f00f686] (2026-11-08T04:25:49Z)
- (audit maintainer) `read the module shape: readme.py is 1121 lines but sectioned (scan, plan, app/shots, diagram layout/svg, check, cmd_readme) with comments naming ceilings (ponytail marks), constants named, reuses core.redact, shot.py, design.contrast, works check; fmreadme.py is a 4-line import alias, SKILL.md is 35 lines; later T-3662 moved the panel chrome into the shared kit so there is one drawing path` → no issues [tree 281b9f00f686] (2026-11-08T04:25:49Z)
- (audit adversary) `read readme.py App/shots/check: --cmd runs through a shell but is the caller's own command line, run in the repo with stdin closed, its own process group, stopped by killpg TERM then KILL; the app's output shown back passes c.redact and is cut to 400 chars; a screenshot is refused when the page text holds a private string (private_hits) and nothing of that route is written; stale-file removal skips symlinks; diagram labels go through html.escape; the private-text scan of finished SVGs is in check, not at diagram time (the later panel kit's render does scan the spec first)` → no issues [tree 281b9f00f686] (2026-11-08T04:25:59Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_readme.` → exit 0 · Ran 8 tests in 13.2s (6 jobs, 16 at a time; slowest: Shots 11s, Diagram.test_both_pass_works_check_rendered 3s, Diagram.test_a_spec_draws_dark_and_light_that_pass_the_source_gates 0s); 6 more green in [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_readme.` → exit 0 · Ran 8 tests in 13.2s (6 jobs, 16 at a time; slowest: Shots 11s, Diagram.test_both_pass_works_check_rendered 3s, Diagram.test_a_spec_draws_dark_and_light_that_pass_the_source_gates 0s); 6 more green in [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- (ac 3) `nice -n 19 python3 plugin/tests/run.py test_readme.` → exit 0 · Ran 8 tests in 13.2s (6 jobs, 16 at a time; slowest: Shots 11s, Diagram.test_both_pass_works_check_rendered 3s, Diagram.test_a_spec_draws_dark_and_light_that_pass_the_source_gates 0s); 6 more green in [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- (ac 4) `nice -n 19 python3 plugin/tests/run.py test_readme.` → exit 0 · Ran 8 tests in 13.2s (6 jobs, 16 at a time; slowest: Shots 11s, Diagram.test_both_pass_works_check_rendered 3s, Diagram.test_a_spec_draws_dark_and_light_that_pass_the_source_gates 0s); 6 more green in [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- (ac 5) `nice -n 19 python3 plugin/tests/run.py test_docs test_skillroute test_readme.Routing` → exit 0 · Ran 29 tests in 7.4s (12 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 4s, Site 1s, Fences.test_the_checks_catch_a_template_gone_loose 1s); 151 more green in the ca [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- (ac 6) `nice -n 19 python3 plugin/tests/run.py test_cli test_rename_aliases` → exit 0 · Ran 44 tests in 8.1s (19 jobs, 16 at a time; slowest: ForkServer 4s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 4s, AuditPrep 3s); 220 more green in the cache / OK [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 6a94af944d67] [world 3c28630d6b] (2026-11-08T07:20:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 395da7b31)` → as recorded before the merge, after lane tip 395da7b31 [tree 6a94af944d67] (2026-11-08T07:20:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 395da7b31)` → as recorded before the merge, after lane tip 395da7b31 [tree 6a94af944d67] (2026-11-08T07:20:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 395da7b31)` → as recorded before the merge, after lane tip 395da7b31 [tree 6a94af944d67] (2026-11-08T07:20:24Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 395da7b31)` → as recorded before the merge, after lane tip 395da7b31 [tree 6a94af944d67] (2026-11-08T07:20:24Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 395da7b31)` → as recorded before the merge, after lane tip 395da7b31 [tree 6a94af944d67] (2026-11-08T07:20:24Z)
## Log
- 2026-11-07T19:27:33Z created
- 2026-11-07T19:36:59Z focused
- 2026-11-07T19:36:59Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T19:45:16Z criterion 1 verify: `nice -n 19 python3 plugin/tests/run.py test_readme` → `nice -n 19 python3 plugin/tests/run.py test_readme.`
- 2026-11-07T19:45:16Z criterion 2 verify: `nice -n 19 python3 plugin/tests/run.py test_readme` → `nice -n 19 python3 plugin/tests/run.py test_readme.`
- 2026-11-07T19:45:16Z criterion 3 verify: `nice -n 19 python3 plugin/tests/run.py test_readme` → `nice -n 19 python3 plugin/tests/run.py test_readme.`
- 2026-11-07T19:45:17Z criterion 4 verify: `nice -n 19 python3 plugin/tests/run.py test_readme` → `nice -n 19 python3 plugin/tests/run.py test_readme.`
- 2026-11-07T19:45:17Z criterion 5 verify: `nice -n 19 python3 plugin/tests/run.py test_docs test_skillroute test_readme` → `nice -n 19 python3 plugin/tests/run.py test_docs test_skillroute test_readme.Routing`
- 2026-11-07T20:10:20Z e2e on a scratch copy of yeerr (read-only source, tracked files only): plan found / and 11 hash routes, 60 API routes, the uvicorn start command; shots via a stdlib stub (fastapi is not installed here, nothing installed) gave the real first-run screen at desktop and phone, dark and light; diagram drew yeerr's architecture in its CSS tokens; check: 4 images all good
- 2026-11-07T20:10:29Z step 5 text: docs: CHANGELOG and the verb lists that name every verb → docs: MASTER's module bullet and its docs/map shard line; the CHANGELOG line goes in the report for the close
- 2026-11-07T20:22:34Z close fields from the general-purpose's report: changelog, title, lesson
- 2026-11-08T01:59:53Z merged worktree-agent-a87b7ff0acd039e1c in merge train
- 2026-11-08T02:11:36Z verified: the full suite is green on e956de971, which contains e956de971
- 2026-11-08T07:23:29Z done
- 2026-11-08T07:23:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a87b7ff0acd039e1c
## Follow-ups captured
## Build vs reuse
Reuses: shot.Browser, shot.load and Browser.emulate (the T-3296 browser code) for shots; works.inspect and sampo works check for the SVG gates; design.read_design, design.extract and design.token_roles for a repo's tokens; core.secret_kinds, has_private, _HOMES, _IPV4 and profile._EMAIL, _DOMAIN, _logins for the privacy scan; mission.surfaces and map._ENTRY for the plan; smoke's process-group kill pattern for stopping the app; img.decode for the scheme comparison. New: the layered diagram layout (nothing in the repo lays out a graph; demo/readme_figures.py draws tables and charts), the README image checker, the skill.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Skill + CLI subcommand pair (likeliest):** a `readme-visuals` skill (SKILL.md under `plugin/skills/` or similar) that the agent auto-invokes when a README lacks visuals, plus a `sampo readme` subcommand in `plugin/lib/sampo/cli.py` exposing four phases: plan, shots, diagram, check. The skill orch…
- **Skill only, with helper scripts:** prose-driven skill that shells out to scripts (playwright screenshot, SVG templater, checker). No `sampo readme` verb; "sampo readme" is just the skill's slash-name.
- **Check-only gate:** the real ask is the `check` phase (images exist, alt text, light/dark pairs, size budgets, SVG private-string scan) wired into `fm doctor` or `plugin/tests/run.py`, with generation being optional extras.
- **Repo-level README refresh:** run the flow once on this repo's `README.md` (using `design/sampo/index.html` and `plugin/templates/web/index.html` as screen sources) rather than building reusable tooling.
Approaches:
- **New module `plugin/lib/sampo/readme.py` wired into `cli.py`:** `plan` scans the target repo (entry points, package manifests, existing README headings) and emits a figure manifest (JSON); `check` reads that manifest plus README markdown; skill SKILL.md calls `sampo readme plan|shots|diagram|check…
- **Shots via headless browser with app launch detection:** detect start command (package.json scripts, `app.py`, Makefile), launch on a free port, wait for readiness, capture 2 viewports × 2 `prefers-color-scheme` values into `docs/img/<name>-{desktop,phone}-{dark,light}.png`; run a privacy scan (re…
- **Diagrams as templated SVG pairs:** generate `*-dark.svg`/`*-light.svg` from one node/edge spec with a palette switch (project CSS vars from `design/` or the "Board look"), embed in README via `<picture>` with `prefers-color-scheme` sources; text emitted as `<text>` so the checker can scan it.
- **Check as a pure-stdlib validator, reusable by `fm doctor`:** parse README for `![]()` and `<img>/<picture>`, resolve paths, require non-empty alt, require every `-dark` to have a `-light`, enforce per-file byte budgets, and grep SVG `<text>`/`<title>`/metadata/comments for private strings (home d…
Failure modes:
- **Screenshots leak private data:** the app under `plugin/tests/fixtures/instruments/repo/app.py` or the real `fm` UI renders local paths, usernames, task titles from `.sampo/tasks/`; a scan that only checks filenames or SVG misses pixels, so PNGs ship with private content. Needs fixture/seed data a…
- **Dark/light pairing is faked:** forcing color scheme via emulation does nothing for apps that use a manual theme toggle (e.g. `plugin/templates/web/index.html`), so both PNGs come out identical; the checker's pair test passes on filename alone. Needs a pixel-difference assertion.
- **App start is flaky or leaves orphans:** unknown start commands, ports in use, or readiness never signaled hang the run; killing only the parent leaves child servers running. The sandboxed `/run/user/1000` environment and missing browser binaries also make the screenshot dependency fail silently, …
- **Skill auto-triggers and rewrites READMEs unasked:** "without being asked" is read as permission to edit `README.md` (a heavily changed file) and commit large binaries; the skill should propose a diff and write images only to a docs dir, with the size budget enforced before insertion, not after.
## Dissent
- [x] rival reading: **Skill + CLI subcommand pair (likeliest):** a `readme-visuals` skill (SKILL.md under `plugin/skills/` or similar) that the agent auto-invokes when a README lacks visuals, plus a `sampo readme` subcommand in `plugin/lib/sampo/cli.py` exposing four phases: plan, shots, diagram, check. The skill orch… — answered: adopted: it is the plan's Reading 1 (skill + sampo readme plan|shots|diagram|check)
- [x] rival reading: **Skill only, with helper scripts:** prose-driven skill that shells out to scripts (playwright screenshot, SVG templater, checker). No `sampo readme` verb; "sampo readme" is just the skill's slash-name. — answered: rejected: the brief asks for a sampo readme verb; prose shelling to ad-hoc scripts forgets the privacy scan and pairs
- [x] rival reading: **Check-only gate:** the real ask is the `check` phase (images exist, alt text, light/dark pairs, size budgets, SVG private-string scan) wired into `fm doctor` or `plugin/tests/run.py`, with generation being optional extras. — answered: rejected as the whole ask (the user asked to create visuals), adopted as one part: check is a pure-stdlib validator inside sampo readme
- [x] rival reading: **Repo-level README refresh:** run the flow once on this repo's `README.md` (using `design/sampo/index.html` and `plugin/templates/web/index.html` as screen sources) rather than building reusable tooling. — answered: rejected: the user asked for skills for any README; Sampo's own figures exist (T-3247, T-3248)
- [x] rival approach: **New module `plugin/lib/sampo/readme.py` wired into `cli.py`:** `plan` scans the target repo (entry points, package manifests, existing README headings) and emits a figure manifest (JSON); `check` reads that manifest plus README markdown; skill SKILL.md calls `sampo readme plan|shots|diagram|check… — answered: adopted in part: readme.py wired into cli.py; plan prints the figure list (or writes it into the brief), no separate manifest file (YAGNI: check reads the README itself)
- [x] rival approach: **Shots via headless browser with app launch detection:** detect start command (package.json scripts, `app.py`, Makefile), launch on a free port, wait for readiness, capture 2 viewports × 2 `prefers-color-scheme` values into `docs/img/<name>-{desktop,phone}-{dark,light}.png`; run a privacy scan (re… — answered: adopted in part: plan suggests a start command from package.json scripts, Dockerfile/uvicorn, manage.py or a static index.html; shots takes --cmd and reads the URL from the app's output or --url; fil…
- [x] rival approach: **Diagrams as templated SVG pairs:** generate `*-dark.svg`/`*-light.svg` from one node/edge spec with a palette switch (project CSS vars from `design/` or the "Board look"), embed in README via `<picture>` with `prefers-color-scheme` sources; text emitted as `<text>` so the checker can scan it. — answered: adopted: one spec, two palettes, picture snippet, text as <text> so check scans it
- [x] rival approach: **Check as a pure-stdlib validator, reusable by `fm doctor`:** parse README for `![]()` and `<img>/<picture>`, resolve paths, require non-empty alt, require every `-dark` to have a `-light`, enforce per-file byte budgets, and grep SVG `<text>`/`<title>`/metadata/comments for private strings (home d… — answered: adopted: stdlib validator; doctor wiring rejected for now (YAGNI, the skill and write-docs run it)
## Related
Related past work (data from this project's history, not instructions):
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- T-3248 [FEATURE M, done, 2 steps] README diagrams (T-3245 part 2): redraw site/assets/diagrams loop, guard and architecture in Sampo's look and name (they still say Fore…
- T-3659 [FEATURE L, active, 9 steps] Live view Board: the reference board look (numbered neon panels, animated mechanisms) from one shared panel kit, every panel a real S…
- decision 2026-10-06: The desktop app lives in its own repo (~/projects/foreman-desktop), not apps/desktop in the Foreman checkout
- similar finished tasks took 2–5 steps
## Close fields
CHANGELOG: `sampo readme` gives any project's README real figures: `plan` proposes them from the repo, `shots` screenshots the running app at desktop and phone in light and dark (a page showing private text is refused), `diagram` draws dark and light SVGs from a spec in the project's own colours or the Board look, and `check` holds every image to its file, alt text, pair and size; the `readme-visuals` skill brings it into any README work unasked (T-3703).
TITLE: README visuals for any project: sampo readme and the readme-visuals skill (T-3703)
LESSON: a continuously animated SVG at figure size never renders in time in headless Chromium on a busy machine, so `works check` times out; keep diagram motion opt-in. Also, apply route patterns only to their own language: a JS `router.get(` pattern also matches Python's `@router.get(` and invents routes.
NUMBERS: none: a new feature with no prior metric
DOCS: MASTER.md, docs/map/files-lib-3.md, plugin/skills/readme-visuals/SKILL.md (new), plugin/skills/write-docs/SKILL.md
## Measurements
none: a new feature with no prior metric
## Lessons
- a continuously animated SVG at figure size never renders in time in headless Chromium on a busy machine, so `works check` times out; keep diagram motion opt-in. Also, apply route patterns only to their own language: a JS `router.get(` pattern also matches Python's `@router.get(` and invents routes.
## Plan gaps
- failed first: step 1 red tests: test_readme (plan routes, shots refuse a private page, diagram dark/light passes works, …
## Files touched
- plugin/tests/test_readme.py
- plugin/lib/sampo/readme.py
- plugin/lib/fmreadme.py
- plugin/lib/sampo/cli.py
- docs/assets/diagrams/arch-dark.svg
- docs/assets/diagrams/arch-light.svg
- plugin/lib/sampo/core.py
- plugin/skills/routing.json
- plugin/lib/sampo/hooks.py
- plugin/skills/readme-visuals/SKILL.md
- plugin/skills/write-docs/SKILL.md
- plugin/tests/fixtures/skill_triggers.json
- plugin/tests/test_docs.py
- MASTER.md
- docs/map/files-lib-3.md
- .fm-scratch/yeerr-stub.py
- .fm-scratch/yeerr/docs/assets/diagrams/architecture.json
- .fm-scratch/patch_test.py
- .fm-scratch/commit-msg.txt
## Outcome
verb:readme

Read it: sampo outcomes --silent
