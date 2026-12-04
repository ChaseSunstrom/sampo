---
id: T-4236
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4327, T-4328, T-4329, T-4330, T-4331]
source: user
created: 2026-11-11T10:28:19Z
updated: 2026-11-26T01:50:48Z
big_branch: big/T-4236
big_cut: 3331b32be420208b344fc9058f7c63b7c1e19bef
batched_in: T-6732
---
# PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted
## Raw request
> PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted
## Interpretation
Reading 1 (taken): everything the user looks at (the pane, the live page, the Board, the terminal, the READMEs) is built from one kit of crafted, animated, real-data panels, checked like a designer would before it is shown. Reading 2 (ruled out): restyle each surface by hand; ruled out because the same faults (empty slots, cut text, lists for charts) came back on each one.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every surface draws from the panel kit and its screenshots pass the design critique — verify with `sampo critique --help`
## Non-goals
## Approach (options → choice → why)
1) One panel kit feeding every surface, then each surface moved onto it; fails if: the terminal cannot draw what the web can, so each panel kind has a cell renderer and an SVG renderer from one model.
2) Restyle each surface on its own; fails if: five looks again.
3) use what exists: the panel kit, the live page, the mod's rows, shot.py, the critique verb, Opus for design work; likely outcome: choice 1.
4) do less: only the live page; fails if: the mod and sampo code stay lists.
Choice: 1 on 3 (75%).
## Risks and rollback
A kit change can break every surface at once: each panel has a rendered snapshot test at three sizes and both themes, and surfaces pin a kit version. Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] the panel kit: every mechanism kind in cells and SVG from one model  <- CURRENT
2. [ ] live page and Board on it, all projects, job and big-task progress
3. [ ] the Claude Code mod and sampo code's terminal UI on it
4. [ ] website, logo, README, demo: true and current
5. [ ] panel and README skills for any project
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:19Z created
- 2026-11-11T16:55:36Z set tier=GIANT
- 2026-11-11T16:55:59Z big expand: made m1=T-4327, m2=T-4328, m3=T-4329, m5=T-4330, m4=T-4331
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: one visual language on every surface: the dense dark board of pictorial, animated mechanisms on real data; a panel is a picture of a mechanism, never a bar or a list
interface: the panel kit: each mechanism kind has one model and two renderers (terminal cells, SVG), so the live page, the Board, the Claude Code mod, sampo code's terminal UI, the website and the README draw the same thing
decision: every screenshot is checked like a designer before it lands (empty slots, cut text, overlap, every size and theme) by sampo critique, and a claim on the site or README is kept only while a check proves it
decision: design work runs on the model made for it (Opus for art and UI); every feature works in the Claude Code plugin, not only in sampo code
## Breakdown
[m1] The panel kit
tier: HUGE
outcome: every mechanism kind draws in cells and in SVG from one model, with real data and motion
covers: 1

[m2] The live page and the Board
tier: HUGE
outcome: the live page and the Board draw from the kit, show all projects, every running job's progress and the big-task tree (T-4223), with no empty slot at any size
after: m1

[m3] The mod and the terminal
tier: XL
outcome: the Claude Code mod and sampo code's terminal UI draw from the kit: all panels, output and tool rows in the chat, progress of queued and background jobs (T-4108)
after: m1

[m4] The face
tier: XL
outcome: the website, logo, README and demo video are current and every claim on them is proved by a check (T-3300, T-3245)
after: m2

[m5] Skills for any project
tier: XL
outcome: the panel, diagram and README skills produce the same quality in another project from one command
after: m1
## Integration
criterion: no surface draws outside the panel kit and each surface's screenshots pass the design critique :: sampo measure surfaces-off-kit --max 0
covers: 1
## Build vs reuse
Reuse: design/sampo tokens, sampo shot, the existing Board panels, the README visuals skill. Build: the panel kit, its QA gate, the skills for other projects. Charting libraries are reused inside artifacts where they fit; the terminal panels are Sampo's own.
## Children
m1 → T-4327  The panel kit  (block ddb1927c)
m2 → T-4328  The live page and the Board  (block 0a824b45)
m3 → T-4329  The mod and the terminal  (block 24e23482)
m5 → T-4330  Skills for any project  (block 20e713f9)
m4 → T-4331  The face  (block 4bf7fd80)
