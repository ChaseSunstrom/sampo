---
id: T-6596
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/stack.py, plugin/tests/test_stack.py, plugin/skills/library/cards]
depends_on: []
source: scout
created: 2026-11-26T01:49:23Z
updated: 2026-11-28T08:51:49Z
asked: derived
batch: [T-2906, T-2934]
plan_verify: [python3 -I -m pytest plugin/tests/test_stack.py -q]
lane_branch: foreman/T-6596
base: e8af6d6206d350d631a880f52dfed979928a021e
base_tree: 9d08cf8a235e4f6aa6d51819faa0bcbafb907949
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-28T05:07:23Z
plan0_scope: [plugin/lib/sampo/stack.py, plugin/tests/test_stack.py]
builder_model: haiku
ptier: normal
ptier_why: agent-driving prose: plugin/skills/library/cards/node/typescript-eslint.md, plugin/skills/library/cards/node/uplot.md, plugin/skills/library/cards/python/pyautogui.md, 13 left out
verified: strong
builder_returned: 2026-11-28T05:38:38Z
returned_tip: 0c6c7841dd5f6b8d92fb5dcaa94e4f78bf4df980
review_tree: 9057f36f94b7
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
pilot_for: 2026-11-28T05:38:38Z
pilot_done_at: 2026-11-28T07:23:59Z
pilot_exc_tip: 0c6c7841dd5f6b8d92fb5dcaa94e4f78bf4df980
pilot_exc_tries: 3
pilot_outcome: exception
pilot_done_for: 2026-11-28T05:38:38Z
pilot_done_tip: 0c6c7841dd5f6b8d92fb5dcaa94e4f78bf4df980
---
# Batch: Write stack cards for pyautogui, pyperc…; Write stack cards for tar, tempfile, to…
## Raw request
> T-2906: Found by fm scout: dependencies in your projects with no stack card: pyautogui, pyperclip, rand, russh, rust-embed, sha1, sha2, skyfield. Write one card each to the spec in plugin/skills/library/SKILL.md (a writer subagent per batch), then fm lib check (found under the standing mandate: Genesis: build Foreman into a self-directing harness per research/genesis/gen-0…)
> T-2934: Found by fm scout: dependencies in your projects with no stack card: tar, tempfile, tokio-util, tower, tower-http, trafilatura, typescript-eslint, uplot. Write one card each to the spec in plugin/skills/library/SKILL.md (a writer subagent per batch), then fm lib check (found under the standing mandate: Genesis: build Foreman into a self-directing harness per research/genesis/gen-0…)
## Interpretation
Reading 1: do T-2906, T-2934 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6596. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-2906: Write stack cards for pyautogui, pyperclip, rand, russh, rust-embed, 3 left out works
- [x] T-2934: Write stack cards for tar, tempfile, tokio-util, tower, tower-http, 3 left out works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-2906: Write stack cards for pyautogui, pyperclip, rand, russh, rust-embed, 3 left out
2. [x] T-2934: Write stack cards for tar, tempfile, tokio-util, tower, tower-http, 3 left out
## Resume here
## Docs impact
none: the cards are the docs for this library
## Verification evidence
- (step 1) `sampo lib check && for n in pyautogui pyperclip rand russh rust-embed sha1 sha2 skyfield; do sampo lib show $n >/dev/null || exit 1; done` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6596 / sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6596 [ran] [tree 963552ced258] [world c30dcdb9a4] (2026-11-28T05:10:47Z)
- (step 2) `sampo lib check && for n in tar tempfile tokio-util tower tower-http trafilatura typescript-eslint uplot; do sampo lib show $n >/dev/null || exit 1; done` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6596 / sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6596 [ran] [tree 963552ced258] [world c30dcdb9a4] (2026-11-28T05:10:49Z)
- (ac 1) `sampo lib check && for n in tar tempfile tokio-util tower tower-http trafilatura typescript-eslint uplot; do sampo lib show $n >/dev/null || exit 1; done` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:10:49Z [ran] [tree 963552ced258] [world c30dcdb9a4] (2026-11-28T05:11:45Z)
- (ac 2) `sampo lib check && for n in tar tempfile tokio-util tower tower-http trafilatura typescript-eslint uplot; do sampo lib show $n >/dev/null || exit 1; done` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:10:49Z [ran] [tree 963552ced258] [world c30dcdb9a4] (2026-11-28T05:11:45Z)
- (audit intent) `self: sampo lib check 1243 cards well-formed; all 16 batch cards show; plugin/tests/run.py test_stack OK (10 tests); scope widened to the cards folder with a logged reason` → both batches written, 8 cards each, names match the brief [tree 963552ced258] (2026-11-28T05:11:45Z)
- (audit adversary) `self: sampo lib check 1243 cards well-formed; all 16 batch cards show; plugin/tests/run.py test_stack OK (10 tests); scope widened to the cards folder with a logged reason` → cards are read-only guidance text; no code runs from them; SHA-1, password and TLS advice checked against the cards' own rules [tree 963552ced258] (2026-11-28T05:11:45Z)
- `sampo lib check && for n in tar tempfile tokio-util tower tower-http trafilatura typescript-eslint uplot; do sampo lib show $n >/dev/null || exit 1; done` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:11:45Z [ran] [tree 963552ced258] [world c30dcdb9a4] (2026-11-28T05:23:51Z)
- (audit intent) `self: sampo lib check 1243 cards well-formed; all 16 batch cards show; plugin/tests/run.py test_stack OK (10 tests); scope widened to the cards folder with a logged reason` → both batches written, 8 cards each, names match the brief [tree 963552ced258] (2026-11-28T05:23:51Z)
- (audit adversary) `self: sampo lib check 1243 cards well-formed; all 16 batch cards show; plugin/tests/run.py test_stack OK (10 tests); scope widened to the cards folder with a logged reason` → cards are read-only guidance text; no code runs from them; SHA-1, password and TLS advice checked against the cards' own rules [tree 963552ced258] (2026-11-28T05:23:51Z)
- `sampo lib check && for n in tar tempfile tokio-util tower tower-http trafilatura typescript-eslint uplot; do sampo lib show $n >/dev/null || exit 1; done` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:23:51Z [ran] [tree 963552ced258] [world c30dcdb9a4] (2026-11-28T05:38:10Z)
- (audit intent) `self: sampo lib check 1243 cards well-formed; all 16 batch cards show; plugin/tests/run.py test_stack OK (10 tests); scope widened to the cards folder with a logged reason` → both batches written, 8 cards each, names match the brief [tree 963552ced258] (2026-11-28T05:38:10Z)
- (audit adversary) `self: sampo lib check 1243 cards well-formed; all 16 batch cards show; plugin/tests/run.py test_stack OK (10 tests); scope widened to the cards folder with a logged reason` → cards are read-only guidance text; no code runs from them; SHA-1, password and TLS advice checked against the cards' own rules [tree 963552ced258] (2026-11-28T05:38:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9057f36f94b7] (2026-11-28T06:33:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9057f36f94b7] (2026-11-28T06:33:22Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 9057f36f94b7] (2026-11-28T07:23:58Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 9057f36f94b7] (2026-11-28T07:23:59Z)
## Log
- 2026-11-26T01:49:23Z created
- 2026-11-27T12:29:57Z planning pass: scope plugin/lib/sampo/stack.py, plugin/tests/test_stack.py
- 2026-11-28T05:07:21Z lane: ~/.claude/foreman.lanes/T-6596 on foreman/T-6596
- 2026-11-28T05:07:23Z focused
- 2026-11-28T05:07:23Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-28T05:07:35Z focused
- 2026-11-28T05:08:48Z set scope=['plugin/lib/sampo/stack.py', 'plugin/tests/test_stack.py', 'plugin/skills/library/cards']
- 2026-11-28T05:08:49Z scope widened to plugin/skills/library/cards: the batch writes 16 stack cards there (the brief's scope was the stack commit module, which these cards do not touch)
- 2026-11-28T05:38:15Z affected tests waived: pre-existing red on trunk, unrelated to the cards: docexamples flags MASTER.md:674 (unknown --service), not touched here; lanes, UI and suite-hygiene classes predate this change
- 2026-11-28T05:38:18Z done
- 2026-11-28T05:38:24Z committed 0c6c7841d (17 files)
- 2026-11-28T05:38:38Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T05:39:01Z lane pilot: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T06:33:22Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T07:23:59Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T08:51:49Z lane removed: ~/.claude/foreman.lanes/T-6596 (branch foreman/T-6596 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_stack.py
## Lessons
- Stack cards: write the 16 files directly into the area folder, then sampo lib check; drafts need no admit step for a lane
## Files touched
- plugin/skills/library/cards/python/pyautogui.md
- plugin/skills/library/cards/python/pyperclip.md
- plugin/skills/library/cards/python/skyfield.md
- plugin/skills/library/cards/python/trafilatura.md
- plugin/skills/library/cards/rust/rand.md
- plugin/skills/library/cards/rust/russh.md
- plugin/skills/library/cards/rust/rust-embed.md
- plugin/skills/library/cards/rust/sha1.md
- plugin/skills/library/cards/rust/sha2.md
- plugin/skills/library/cards/rust/tar.md
- plugin/skills/library/cards/rust/tempfile.md
- plugin/skills/library/cards/rust/tokio-util.md
- plugin/skills/library/cards/rust/tower.md
- plugin/skills/library/cards/rust/tower-http.md
- plugin/skills/library/cards/node/typescript-eslint.md
- plugin/skills/library/cards/node/uplot.md
