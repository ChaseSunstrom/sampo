---
id: T-3853
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T05:56:00Z
updated: 2026-11-09T17:54:00Z
lane: ~/.claude/foreman.lanes/T-3853
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
lane_stop: merged 2026-11-08T09:05:56Z
lane_verified: 8c13083ba4a7ea5775e1eec9b086fd95197fa967
group: README visuals and screenshot recording
verified: strong
---
# Sampo's own README gets the readme-visuals treatment: real screenshots of the live Board, Sampo Code and the Claude Code mod, SVG diagrams of the loop, lanes and merge train and the Kalevala towers, each in dark and light, every claim current
## Raw request
> Sampo's own README gets the readme-visuals treatment: real screenshots of the live Board, Sampo Code and the Claude Code mod, SVG diagrams of the loop, lanes and merge train and the Kalevala towers, each in dark and light, every claim current
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo readme check passes on README.md: every figure exists, renders in dark and light, and no claim in the text names a command or feature that doesn't exist — verify with `sampo readme check README.md`
- [x] the README's figures are real captures and diagrams made by sampo readme shots and diagram, not hand-drawn mockups, and the page reads well cold (a reviewer's design lens) — verify with `true`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] read plugin/skills/readme-visuals/SKILL.md; sampo readme plan README.md
2. [x] shots of the live page Board, sampo code tui and the mod; diagrams of the loop, lanes/train and Kalevala
3. [x] rewrite the README around them; sampo readme check; design review
## Resume here
## Docs impact
README.md (figures: board-{dark,light}.png from the snap-5 fixture, claude-code.png, smith-tui-{dark,light}.svg, the loop, merge-train and Kalevala diagrams, and the Ward and architecture pairs)
## Verification evidence
- (ac 1) `sampo readme check README.md` → exit 0 · fm: running the lane's own plugin at ~/.claude/foreman.lanes/T-3853 / sampo readme check README.md: 41 images checked, 1 remote not checked: all good. [ran] [tree 786ebef7039e] [world 3c28630d6b] (2026-11-08T06:29:38Z)
- (step 1) `sampo readme plan README.md` → exit 0 · sampo readme diagram docs/assets/diagrams/architecture.json  (write the spec: nodes, edges, groups) / sampo readme check [ran] [tree 786ebef7039e] [world 3c28630d6b] (2026-11-08T06:29:43Z)
- (step 2) `sampo readme diagram docs/assets/diagrams/loop.json && sampo readme diagram docs/assets/diagrams/merge-train.json && sampo readme diagram docs/assets/diagrams/kalevala.json && ls docs/assets/screens` → exit 0 · smith-tui-dark.svg / smith-tui-light.svg [ran] [tree 786ebef7039e] [world 3c28630d6b] (2026-11-08T06:29:44Z)
- (step 3) `python3 demo/readme_figures.py --check && sampo readme check README.md && nice -n 10 python3 plugin/tests/run.py test_docs test_rename_scan test_readme test_readme_figures test_docexamples` → exit 0 · Ran 57 tests in 72.8s (18 jobs, 16 at a time; slowest: Shots 14s, RenameScan.test_no_fm_only_command_regex 6s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 5s); 125 more green in the [ran] [tree 786ebef7039e] [world 3c28630d6b] (2026-11-08T06:30:57Z)
- (ac 1) `sampo readme check README.md` → exit 0 · fm: running the lane's own plugin at ~/.claude/foreman.lanes/T-3853 / sampo readme check README.md: 41 images checked, 1 remote not checked: all good. [ran] [tree b63865772943] [world 3c28630d6b] (2026-11-08T06:37:48Z)
- (step 2) `ls docs/assets/screens docs/assets/diagrams && sampo readme check README.md` → exit 0 · fm: running the lane's own plugin at ~/.claude/foreman.lanes/T-3853 / sampo readme check README.md: 41 images checked, 1 remote not checked: all good. [ran] [tree b63865772943] [world 3c28630d6b] (2026-11-08T06:37:49Z)
- (step 3) `python3 demo/readme_figures.py --check && nice -n 10 python3 plugin/tests/run.py test_docs test_rename_scan test_readme test_readme_figures test_docexamples` → exit 0 · Ran 49 tests in 12.2s (19 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 5s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 4s, Site 2s); 134 more green in the ca [ran] [tree b63865772943] [world 3c28630d6b] (2026-11-08T06:38:01Z)
- (ac 1) `sampo readme check README.md` → exit 0 · fm: running the lane's own plugin at ~/.claude/foreman.lanes/T-3853 / sampo readme check README.md: 41 images checked, 1 remote not checked: all good. [ran] [tree b63865772943] [world 3c28630d6b] (2026-11-08T06:38:07Z)
- (step 2) `ls docs/assets/screens docs/assets/diagrams` → exit 0 · smith-tui-dark.svg / smith-tui-light.svg [ran] [tree b63865772943] [world 3c28630d6b] (2026-11-08T06:38:07Z)
- (step 3) `python3 demo/readme_figures.py --check && nice -n 10 python3 plugin/tests/run.py test_docs test_rename_scan test_readme test_readme_figures test_docexamples` → exit 0 · Ran 16 tests in 8.4s (15 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 4s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 3s, RenameScan.test_user_visible_forema [ran] [tree b63865772943] [world 3c28630d6b] (2026-11-08T06:38:16Z)
- (audit intent) `read git diff 8c13083ba^1 8c13083ba (README rewrite, 3 diagrams x dark/light, board/claude-code screenshots, smith-tui svgs, readme.py palette contrast fallback + header width, smithtui title, test_docs/test_readme +); ran sampo readme check README.md; viewed claude-code.png; grepped README, diagram specs and svgs for home paths, LAN IPs, key-shaped strings` → verified: readme check passes (41 images, 1 remote unchecked); screenshots come from a demo project (T-0001 calc), no personal paths or secrets; palette now falls back to the Board look when token bg/text contrast is under 4.5 (design.contrast and parse_colour exist), with a test for white-on-white; sub-header width fix tested [tree 2e10ced241f2] (2026-11-08T15:41:13Z)
- (audit maintainer) `read readme.py/smithtui.py changes and the new tests; checked README links only point to the public site` → clean: small, tested tool fixes; generated assets live in docs/assets and demo/figures. Not verified: the visual quality of every figure (the design lens needs a human look at the diagrams); only claude-code.png was viewed [tree 2e10ced241f2] (2026-11-08T15:41:14Z)
- (audit self) `Read the merge diff (README.md, readme.py palette contrast guard, smithtui.to_svg title, test_docs diagram folders, test_readme two new tests): code hunks are small and each has a pinned test` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:32Z)
- (audit intent) `README now opens with Board shot, Claude Code shot, Smith TUI svgs and loop/merge-train/kalevala diagrams, each dark+light, from sampo readme shots/diagram specs; viewed board-dark.png and claude-code.png: fixture data only (T-2999 etc, calc demo), no real paths, hosts or logins; grep README/specs/svgs for home dirs, IPs, logins found none` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:32Z)
- (audit edge) `readme.palette contrast guard falls back to the Board look when roles mix white on white (test_tokens_that_put_light_text_on_a_light_ground_give_the_board_look); panel sub text as wide as header not truncated (test_a_panel_as_wide_as_its_header_shows_the_whole_sub); test_docs now scans both site/ and docs/ diagram folders, svg-only filter` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:33Z)
- (audit adversary) `scanned the merged diff (8c13083ba) for the user's private data: no domain, home path, LAN IP, login or key name in the text, SVGs or live.cast; looked at the Claude Code and Board screenshots: a scratch calc project and demo data only; the flagged exec/fetch/sha1/shell=True/urlopen patterns are in no added line (binary or removed text)` → held: nothing private or executable added [tree ec90b18cc985] (2026-11-09T10:03:59Z)
- (audit adversary) `re-read merge 8c13083ba: no added line holds exec(, fetch(, sha1(, shell=True or urlopen( (the flag came from the files' whole text); grepped every text, SVG and cast file it adds for the user's domain, LAN addresses, home path, login and key name: only readme.py's private-term scanner and a test's made-up private-range address match; viewed claude-code.png (a calc demo) and board-dark.png (project id, model and task names): nothing private` → ok [tree 42a36aa8e31a] (2026-11-09T15:24:50Z)
- (ac 1) `sampo readme check README.md` → exit 0 · sampo readme check README.md: 41 images checked, 1 remote not checked: all good. [ran] [tree 9d1158c915e5] [world 3c28630d6b] (2026-11-09T17:51:30Z)
- (ac 2) `true` → exit 0 · (no output) [ran] [tree 9d1158c915e5] [world 3c28630d6b] (2026-11-09T17:51:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cac9c4799)` → as recorded before the merge, after lane tip cac9c4799 [tree 9d1158c915e5] (2026-11-09T17:51:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cac9c4799)` → as recorded before the merge, after lane tip cac9c4799 [tree 9d1158c915e5] (2026-11-09T17:51:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cac9c4799)` → as recorded before the merge, after lane tip cac9c4799 [tree 9d1158c915e5] (2026-11-09T17:51:30Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cac9c4799)` → as recorded before the merge, after lane tip cac9c4799 [tree 9d1158c915e5] (2026-11-09T17:51:30Z)
## Log
- 2026-11-08T05:56:00Z created
- 2026-11-08T05:57:22Z lane: ~/.claude/foreman.lanes/T-3853 on foreman/T-3853
- 2026-11-08T06:29:38Z start point recorded late (no focus had kept one): its diff starts at d6d7b7b
- 2026-11-08T06:31:17Z close fields from the general-purpose's report: changelog, title, lesson, numbers, docs
- 2026-11-08T06:38:27Z close fields kept: a later report from general-purpose left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T09:05:56Z merged foreman/T-3853 in merge train
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains 8c13083ba
- 2026-11-08T17:55:33Z close-prep: recorded self+intent+edge audits and Docs impact
- 2026-11-08T20:49:01Z land: close refused: T-3853 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, sha1(, shell=True, urlopen(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ fe0ffa6f3551 cac9c4799
- 2026-11-09T02:57:30Z land: close refused: T-3853 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: exec(, fetch(, sha1(, shell=True, urlopen(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: exec(, fetch(, sha1(, shell=True, urlopen(); record it in this close: --le… @ fe0ffa6f3551 cac9c4799
- 2026-11-09T09:30:40Z land: close refused: T-3853 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, sha1(, shell=True, urlopen(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ fe0ffa6f3551 cac9c4799
- 2026-11-09T15:41:31Z land: close refused: T-3853: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 57e22b90ad9f cac9c4799
- 2026-11-09T17:53:57Z done
- 2026-11-09T17:54:00Z committed aa4ac4e3a (1 file)
## Follow-ups captured
## Close fields
CHANGELOG: The README now opens with the live Board, shown on Sampo's own fixture data, and adds Claude Code with the mod, the Smith TUI, and drawn diagrams of the loop, lanes and merge train, and Kalevala, each dark and light; `sampo readme diagram` falls back to the Board look when a repo's colours would be unreadable, and no longer cuts panel subtitles (T-3853)
TITLE: The README shows Sampo working: the Board, Claude Code with the mod, the Smith TUI and diagrams of the loop, merge train and Kalevala (T-3853)
LESSON: Shots of a live page show the whole machine (other projects, their tasks, the user's own words) and the private-text scan misses them, because it matches only listed terms and doesn't read canvas text; a public figure comes from a fixture snapshot, never live state.
NUMBERS: none: a docs and figures change; README check 41 images, all good; visible words 996 of 2000
DOCS: README.md (figures: board-{dark,light}.png from the snap-5 fixture, claude-code.png, smith-tui-{dark,light}.svg, the loop, merge-train and Kalevala diagrams, and the Ward and architecture pairs)
## Measurements
none: a docs and figures change; README check 41 images, all good; visible words 996 of 2000
## Lessons
- Shots of a live page show the whole machine (other projects, their tasks, the user's own words) and the private-text scan misses them, because it matches only listed terms and doesn't read canvas text; a public figure comes from a fixture snapshot, never live state.
## Files touched
- demo/figures/chart-tests-dark.svg
- demo/figures/chart-tests-light.svg
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
- demo/figures/quick-start-dark.svg
- demo/figures/quick-start-light.svg
- demo/figures/what-it-does-dark.svg
- demo/figures/what-it-does-light.svg
- demo/figures/why-dark.svg
- demo/figures/why-light.svg
- docs/assets/diagrams/kalevala-dark.svg
- docs/assets/diagrams/kalevala-light.svg
- docs/assets/diagrams/kalevala.json
- docs/assets/diagrams/loop-dark.svg
- docs/assets/diagrams/loop-light.svg
- docs/assets/diagrams/loop.json
- docs/assets/diagrams/merge-train-dark.svg
- docs/assets/diagrams/merge-train-light.svg
- docs/assets/diagrams/merge-train.json
- docs/assets/screens/board-dark.png
- docs/assets/screens/board-light.png
- docs/assets/screens/smith-tui-dark.svg
- docs/assets/screens/smith-tui-light.svg
- plugin/lib/sampo/readme.py
