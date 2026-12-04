---
id: T-6783
type: CLEAN
tier: M
status: planned
priority: normal
scope: [mods/sampo-ui/README.md, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/tests/pictures.test.tsx, plugin/tests/test_board.py, plugin/tests/test_mod_kitpane.py, plugin/web/live/board.js]
depends_on: [T-5059, T-5174, T-5270]
source: user
created: 2026-11-26T01:51:15Z
updated: 2026-12-02T09:45:22Z
asked: derived
batch: [T-5176, T-5272]
---
# Batch: The Board keeps no canvas painter the k…; The mod keeps no canvas picture
## Raw request
> T-5176: Child unpaint of T-4328 (The live page and the Board): The Board keeps no canvas painter the kit replaced
> T-5272: Child unpaint of T-4329 (The mod and the terminal): The mod keeps no canvas picture
## Interpretation
Reading 1 (chosen): one batch of the two CLEAN children (T-5176 remove the Board's replaced canvas painters from board.js and their model code; T-5272 remove the mod's canvas pictures from canvas.ts, pictures.test.tsx and the README). One plan read, one gate run, one review and one commit. Reading 2: two tasks; ruled out because both are the same unpaint of the kit transition (T-4328, T-4329) and share test scope. Reading 3: leave canvas.ts until nothing else draws with it; ruled out as a separate step of T-5272, not a separate task.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5176: with a board.kit entry for every panel the Board opens no canvas, and test_board checks its data and All mode against board.kit — verify with `python3 plugin/tests/run.py test_board`
- [ ] T-5272: canvas.ts keeps none of the mechanism pictures, no mod file imports one, and pictures.test.tsx tests none — verify with `python3 plugin/tests/run.py test_mod_kitpane`
- [ ] T-5272: the mod README describes the kit pane and names no canvas picture (test_mod_kitpane is a new file created in step 2) — verify with `python3 plugin/tests/run.py test_mod_kitpane -k ReadmeNamesNoPicture`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the kit (board.kit and the mod's kit pane) already draws every panel the painters drew; delete the painters in board.js and move the painter cases of test_board.py onto kit entries. fails if: a panel has no kit entry yet, so its deletion drops it from the Board. 2. do less: delete only the Board painters (T-5176) and keep canvas.ts until a later task; likely outcome: T-5272 stays open and the mod keeps a dead picture set. 3. keep the canvas as a fallback renderer behind a flag; fails if: the flag keeps the dead path alive and the README still names pictures. Choice 1 (75%): the kit is the replacement the T-4328 and T-4329 tasks already shipped, so deleting the painters is the unpaint they ask for; option 2 leaves dead code; option 3 keeps two renderers.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5176 red first: a board.kit completeness check in test_board (every Board panel has a kit entry); it fails until the painters are gone  <- CURRENT
2. [ ] T-5176: delete the replaced painters and their model code in plugin/web/live/board.js; keep the mount, update and boardModel calls live.js makes
3. [ ] T-5272 red first: plugin/tests/test_mod_kitpane.py (new) checks the mod sources and README for canvas picture names; fails now
4. [ ] T-5272: delete the pictures and their tests in mods/sampo-ui/hooks/canvas.ts and mods/sampo-ui/tests/pictures.test.tsx; rewrite the README pane paragraph for the kit pane
5. [ ] Close: sampo task finish T-6783 with the lens edge: a panel with no kit entry is caught by the completeness check
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:15Z created
## Follow-ups captured
