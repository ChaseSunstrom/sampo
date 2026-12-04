---
id: T-3190
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T10:07:44Z
updated: 2026-11-09T09:05:39Z
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T09:58:19Z
plan0_scope: []
builder_returned: 2026-11-06T10:03:04Z
lane_stop: merged 2026-11-08T09:05:56Z
lane_verified: 36a5d3cad735b9622ea1d553eaad4c54e1beead6
verified: ok
unproven: [docs, typed]
---
# Repo DESIGN.md records Sampo's direction (## Point of view, ## Direction with audacity bold), so UI edits stop prompting for one
## Raw request
> No DESIGN.md has a '## Direction' section, so every UI edit prompts for one (T-3170 noticed): write the live page's and the site's direction (modern dashboard by default, forge as a setting; crafted, detailed, animated, never cartoonish) into DESIGN.md
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] DESIGN.md at the repo root has a concrete ## Point of view and a ## Direction naming audacity bold: modern dashboard with real charts by default, the illustrated forge only as a setting; crafted, detailed, animated, never cartoonish; both themes and phone width — verify with `sampo design sprint . | grep -q '✓ 1 brief' && sampo design sprint . | grep -q '✓ 2 direction'`
- [x] a UI edit in this repo no longer gets the design-direction note (hooks._design_note finds the direction) — verify with `python3 plugin/tests/run.py test_design`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write DESIGN.md (Point of view, Direction, a pointer to design/sampo/tokens.json for tokens)
2. [x] verify the sprint's brief and direction stages pass
## Resume here
## Docs impact
DESIGN.md added at the repo root with a Point of view and a Direction (audacity bold) section.
## Verification evidence
- (step 1) `sampo design sprint .` → ✗ exit 1 · · 4 build     the UI files under the root pass fm design lint / · 5 critique  the gates DESIGN.md opts into under ## Gates pass [ran] [tree aedf6cb90901] [world 2f1906870a] (2026-11-06T09:58:35Z)
- (step 1) `python3 plugin/tests/run.py test_design` → exit 0 · Ran 153 tests in 188.9s (33 jobs, 16 at a time; slowest: Rendered 18s, Xray 3s, StaticGates 2s) / OK [ran] [tree aedf6cb90901] [world 2f1906870a] (2026-11-06T10:01:49Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_rename_scan` → exit 0 · Ran 218 tests in 139.2s (61 jobs, 16 at a time; slowest: RenameScan 7s, ViewsRepair 3s, LockProbe 2s) / OK [ran] [tree aedf6cb90901] [world 2f1906870a] (2026-11-06T10:03:00Z)
- (audit self) `read the 19-line DESIGN.md added in 36a5d3cad; checked design/sampo/tokens.json exists and no token values are copied; has ## Point of view and ## Direction with 'audacity: bold'` → clean: docs only, matches brief and memory design-taste direction [tree 2e10ced241f2] (2026-11-08T15:35:20Z)
- (step 2) `ran sampo design sprint . on the merged tree: stages 1 brief and 2 direction pass (audacity bold); stage 3 tokens is out of scope (tokens live in design/sampo/tokens.json by design)` → brief ok, direction ok [tree 5c36e2e359fd] (2026-11-08T17:57:29Z)
- (audit self) `Read the merged DESIGN.md diff (19 added lines): Point of view and Direction with 'audacity: bold', points to design/sampo/tokens.json without copying values; docs only, no code, no exec or secrets; sprint stages 1-2 re-run pass` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:30Z)
- (ac 1) `sampo design sprint . | grep -q '✓ 1 brief' && sampo design sprint . | grep -q '✓ 2 direction'` → exit 0 · (no output) [ran] [tree 56d8a54b2da3] [world 3c28630d6b] (2026-11-09T09:04:32Z)
- (ac 2) `python3 plugin/tests/run.py test_design` → exit 0 · Ran 30 tests in 10.1s (10 jobs, 16 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 7s, Rendered.test_icons_blank_clipped_still_and_duplicate_fai [ran] [tree 56d8a54b2da3] [world 3c28630d6b] (2026-11-09T09:04:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 078ae228f)` → as recorded before the merge, after lane tip 078ae228f [tree 56d8a54b2da3] (2026-11-09T09:04:32Z)
## Log
- 2026-11-05T10:07:44Z created
- 2026-11-06T03:11:43Z planned from capture
- 2026-11-06T09:58:18Z focused
- 2026-11-06T09:58:19Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-07T16:59:16Z criterion 1 verify: `sampo design sprint .` → `sampo design sprint . | grep -q '✓ 1 brief' && sampo design sprint . | grep -q '✓ 2 direction'`
- 2026-11-08T09:05:56Z merged worktree-agent-a50a0db77cf311b6c in merge train
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains 36a5d3cad
- 2026-11-08T17:57:30Z close-prep: self audit re-recorded, step 2 evidence (sprint brief+direction pass)
- 2026-11-08T20:19:20Z land: close refused: T-3190 not finished, nothing ran:; audit missing: adversary (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 05984f05d71c 078ae228f
- 2026-11-09T02:56:11Z land: close refused: T-3190 not finished, nothing ran:; audit missing: adversary (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 05984f05d71c 078ae228f
- 2026-11-09T09:05:14Z done
- 2026-11-09T09:05:27Z committed 7b634afc1 (1 file)
- 2026-11-09T09:05:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a50a0db77cf311b6c (branch foreman/T-3190 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2904 [CLEAN M, dropped, 1 steps] Keep 12's port scripts (port.py, annotate.py) in the repo under site/tools, writing…
- T-3054 [FEATURE L, done, 4 steps] The live page goes modern: a clean dashboard with modern charts by default, the forge look as a setting — lesson: A review suggestion t…
- decision 2026-11-03: [cites: user 2026-11-03 'remaking number 2 … more artifact direction'] T-2788 direction: remake direction 2 (Ilmarinen's forge) with the Sampo relic…
- similar past tasks were L: consider --tier L
- similar finished tasks took 4–9 steps
## Behaviour lock
Docs only: DESIGN.md is new; no code changes. test_design still passes.
## Close fields
CHANGELOG: The repo now has a DESIGN.md recording Sampo's point of view and direction (modern dashboard with real charts by default, the forge only as a setting), so editing UI files here no longer prompts for a design direction. (T-3190)
TITLE: DESIGN.md records Sampo's design direction (T-3190)
DOCS: DESIGN.md added at the repo root with a Point of view and a Direction (audacity bold) section.
## Files touched
- DESIGN.md
