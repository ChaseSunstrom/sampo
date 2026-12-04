---
id: T-1217
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-10-16T15:23:33Z
updated: 2026-12-04T01:08:25Z
builder: 2026-12-04T00:54:44Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-127
lane_branch: worktree-wf_6d4234eb-e87-127
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-04T01:03:46Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FIX S closes (1032) held on the first finish 92% of the time: 22 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-04T01:04:05Z
---
# Foreman-ui pane: Claude Code paints the docked pane's background #262626 (48;2;38;38;38, 4
## Raw request
> foreman-ui pane: Claude Code paints the docked pane's background #262626 (48;2;38;38;38, 43,894 cells in the 1.2.35 recording) while the mod's Raster charts use the terminal's default background, so the pane reads as gray and dark patches; make the chart cells use the pane's background (or none of their own) so the pane is one surface
## Interpretation
Reading 1 (chosen): Claude Code paints the docked pane's ground itself (#262626) while the mod's Raster chart cells carry the sentinel bg 0x01000000 (terminal default, DEFAULT_BG in hooks/kit.ts), so charts show as darker patches; the pane must be one surface: it opens with an explicit backgroundColor in every palette (today only the Board palette does, register.tsx openPane) and every Raster cell drawn inside the pane carries that same ground, not the terminal default. Chat rows and the band outside the pane keep the terminal default. Reading 2 (ruled out): change the host's own paint or ask Claude Code to expose its ground, because the mod cannot change the host and the mod already owns the pane backdrop through $.ui.open backgroundColor.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A new test mods/sampo-ui/tests/ground.test.tsx passes: with the pane ground set, no decoded Raster cell in the pane (every palette) has bg 0x01000000, and outside the pane cells still carry it; the whole mod suite stays green — verify with `test -f mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui`
- [ ] openPane passes an explicit backgroundColor for every palette, not only the Board's, asserted in the same test file — verify with `grep -q backgroundColor mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui`
## Non-goals
## Approach (options → choice → why)
Option 1: a module level pane ground in hooks/kit.ts (set by the pane draw, cleared for the chat and band draws) that cells() substitutes for DEFAULT_BG, plus openPane always passing backgroundColor; likely outcome: one surface in all palettes, memoised cells keyed by the ground so the cache stays correct. Option 2: use-what-exists: only widen the existing isBoard() backdrop in openPane to every palette and leave DEFAULT_BG cells; likely outcome: charts still show terminal default over the painted backdrop, the patches remain. Option 3: do-less: document the gray patches; fails if the pane still reads as two surfaces, which is the request. Option 4: give each chart builder (gantt, bars, spark, lanes) its own bg argument; fails if a new chart forgets it and drift returns, and it touches every caller. Choice 1 (70%): one substitution point in cells() covers every chart present and future, with a test that sweeps all pane Rasters for the sentinel.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write mods/sampo-ui/tests/ground.test.tsx first (red): mount the pane from tests/fixtures/board-busy.ts in each palette, decode every Raster cells prop, assert no bg equals 0x01000000 inside the pane and that the band and chat rows still use it
2. [ ] Add the pane ground to hooks/kit.ts cells() (replace DEFAULT_BG when set; include the ground in the CELL_MEMO and canvas key), set it where the pane draws and clear it for chat and band draws
3. [ ] Make openPane in hooks/register.tsx pass backgroundColor for every palette; update the baseline palette fixtures and golden frame only if they legitimately change (tools/pane_replay.py golden --update)  <- CURRENT
4. [ ] Run claude plugin test mods/sampo-ui and the pane replay golden check; note in README.md that the pane is one surface
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `test -f mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:06:02Z)
- (ac 2) `grep -q backgroundColor mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui` → ✗ exit 2 (never ran: no mods/sampo-ui/tests/ground.test.tsx) · grep: mods/sampo-ui/tests/ground.test.tsx: No such file or directory [ran] [world c30dcdb9a4] (2026-12-03T19:06:02Z)
- (ac 1) `test -f mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:48:57Z)
- (ac 2) `grep -q backgroundColor mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui` → ✗ exit 2 (never ran: no mods/sampo-ui/tests/ground.test.tsx) · grep: mods/sampo-ui/tests/ground.test.tsx: No such file or directory [ran] [world c30dcdb9a4] (2026-12-04T00:48:57Z)
- (ac 1) `test -f mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:54:26Z)
- (ac 2) `grep -q backgroundColor mods/sampo-ui/tests/ground.test.tsx && claude plugin test mods/sampo-ui` → ✗ exit 2 (never ran: no mods/sampo-ui/tests/ground.test.tsx) · grep: mods/sampo-ui/tests/ground.test.tsx: No such file or directory [ran] [world c30dcdb9a4] (2026-12-04T00:54:26Z)
## Log
- 2026-10-16T15:23:33Z created
- 2026-10-20T17:21:09Z blocked: needs the foreman-ui mod update the user must approve (installed 0.7.0, repo 0.18.2); the pane background can't be checked or changed on the old mod
- 2026-11-06T19:15:05Z unblocked
- 2026-11-06T19:15:06Z unblocked: claude plugin list shows foreman-ui 0.20.0 enabled, read from ~/.claude/foreman/mods/foreman-ui; the old 0.7.0 mod this waited on is gone
- 2026-12-04T00:54:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-1217.builder.md
- 2026-12-04T01:03:46Z focused
- 2026-12-04T01:03:46Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-04T01:04:00Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5269 [FEATURE M, planned, 2 steps] One row table for the chat tool rows and the sampo code activity rows
- T-5274 [FEATURE M, planned, 2 steps] The details page draws LANES, MERGE and CPU from the kit
- T-5273 [FEATURE M, planned, 2 steps] Every job in the band with its gauge
- decision 2026-11-04: [confidence: 90%] Snapshot before a one-way step: ground (done by recon: mods/foreman-ui kit.ts/register.tsx/rows.tsx, smithtui.py, tokens.json, pan…
