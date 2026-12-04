---
id: T-5601
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T07:09:11Z
builder_model: haiku
base: c80cf4faad6b7f6df40f0c87b927d8389b46ab9d
base_tree: 52c6e3a4ee7085580cbf072800289dcc506e6423
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:26:55Z
plan0_scope: []
review_tree: 936caee81f09
builder_returned: 2026-11-22T06:50:27Z
reviewed_tip: 4c9185c68b0d624a1e50bd93c20301261201f0b4
accepted_at: 1795330330.3
lane_stop: merged 2026-11-22T07:05:13Z
verified: strong
unproven: [docs, perf-typed]
---
# Sampo's big skills (sampo:brainstorm and other skills over ~8 KB) run forked or load…
## Raw request
> PERFORMANCE: Sampo's big skills (sampo:brainstorm and other skills over ~8 KB) run forked or load their bodies on demand, so a compaction stops re-attaching their full text; 44.5M re-read tokens (6% of all reads) came from two skill bodies re-attached at every compaction (~1.3M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): Claude Code re-attaches an invoked skill's whole SKILL.md body after every compaction (mined: 26 compactions re-attached sampo:brainstorm's 7,000 chars; 44.5M re-read tokens in 3 days), so the resident text must be a stub and the procedure must load on demand. Built as: SKILL.md = frontmatter + a stub of at most ~2,500 chars (when to use, one line per step, 'Read references/procedure.md for the full steps; after a compaction read it again'), and the old body moves to references/procedure.md (a tool result, which a compaction summarises instead of re-attaching). Applied to sampo:brainstorm (6.8 KB, plugin/skills/brainstorm/SKILL.md; its references/ dir exists) and the Sampo skills over 8 KB: sampo:directions (8.8 KB, references/ exists). sampo:playbooks (9.5 KB) is an index whose rule is checked by 'sampo check playbooks' (test_docs.py:321): left as a captured follow-up unless its stage INDEX.md files already hold every row. A doctor check (doctor.py:27 SKILL_MAX is 10000, applied at doctor.py:376) gains a per-skill resident cap for the lean skills so a body cannot grow back.
Reading 2 (ruled out): fork the skills with 'context: fork' or a PreToolUse hook on Skill that says 'run this in a fork' (automation-lead.md proposal 4). Ruled out: brainstorm captures and focuses a task, asks the user to tick the catalogue and records decisions (steps 1, 7, 8), and directions asks the user to pick one of six; a forked subagent cannot ask the user and its state writes are not the main thread's, so the lead would still need the procedure.
Reading 3 (ruled out): shorten the skills in place. Ruled out: brainstorm's long lines are the procedure; cutting them changes behaviour that tests pin (test_brainstorm_skill.py splits on steps 3 and 4).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo:brainstorm and sampo:directions SKILL.md are stubs within their resident caps, each names its references/procedure.md and the file holds the full steps; doctor flags a stub over its cap — verify with `python3 plugin/tests/run.py test_lean_skills`
- [x] the existing skill, doc, taste and doctor tests still pass reading the split files — verify with `python3 plugin/tests/run.py test_brainstorm_skill test_docs test_taste_ledger test_extras test_which test_doctor`
## Non-goals
No fork or Skill-tool hook. No change to artifact-design and workflow-authoring (not Sampo's skills: their text comes from the Claude Code harness). No change to skill descriptions or which.py (reads name and description only, which.py:50). playbooks is not split here (see Interpretation). No change to how a skill is chosen or invoked.
## Approach (options → choice → why)
Options:
A. Per skill, move the body after the frontmatter to references/procedure.md (brainstorm, directions) and write the stub; add LEAN_SKILLS = {'brainstorm': 2500, 'directions': 3000} to doctor.py next to SKILL_MAX (doctor.py:27) and flag a SKILL.md over its cap at doctor.py:376; update the tests that read the body: test_brainstorm_skill.py (splits SKILL at steps 3 and 4: point at the reference), test_taste_ledger.py:365 and :382 and test_docs.py:274-276 and test_extras.py:154 (directions words: read the stub plus the reference). Fails if: a test pins a word that ends up in neither file, or test_docs.py:229-231 (every  named in a body must exist) misses the new file.
B. Fork the skills. Fails if: they ask the user questions and write state from the main thread (see Interpretation).
C. use what exists: intake/SKILL.md already works this way (a 5.7 KB body naming references/*.md for the details, intake/SKILL.md:11,23,38): copy that shape and add no new mechanism beyond the cap. Fails if: a stub that only points is skipped by the model: the stub keeps the step headings so it can act without the Read, and says so.
D. do less: only brainstorm. Fails if: directions (8.8 KB) re-attaches the same way after its first use, and the task names every skill over ~8 KB.
Choice A with C's shape (82%): the stub is what survives a compaction, the cost is one Read per use, and the cap keeps it that way. Tests: plugin/tests/test_lean_skills.py (new), test_brainstorm_skill, test_docs, test_taste_ledger, test_extras, test_which, test_doctor green.
## Risks and rollback
Risk: a model that skips the Read follows only the stub: it lists each step's heading and the verbs, enough to start, and 'after a compaction read references/procedure.md again' is its last line. Risk: which.py or the skill listing reads the first lines of SKILL.md: frontmatter stays byte for byte. Rollback: git revert; the body returns to SKILL.md.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/skills/brainstorm/SKILL.md, plugin/skills/directions/SKILL.md.
## Execution prompt
## Steps
1. [x] TEST first plugin/tests/test_lean_skills.py: for brainstorm and directions the SKILL.md is within the cap, has unchanged frontmatter, names references/procedure.md and 'read it again after a compaction'; references/procedure.md exists and holds every numbered step; doctor reports a fixture stub over its cap.
2. [x] brainstorm: move the body after SKILL.md:5 into plugin/skills/brainstorm/references/procedure.md, write the stub (one line per step 1-8); point test_brainstorm_skill.py (:13-30 and its other splits) at the reference.
3. [x] directions: the same for plugin/skills/directions/SKILL.md (procedure from line 29); keep in the stub every word test_taste_ledger.py:365/:382, test_docs.py:274-276 and test_extras.py:154 pin, or read the reference in that test.
4. [x] doctor.py:27 LEAN_SKILLS caps and the check at doctor.py:376; capture the playbooks index split as a follow-up (sampo capture) naming test_docs.py:321.
## Resume here
<!-- auto -->
- 2026-11-22T06:40:23Z steps 4/4 done
- git: worktree-agent-a7962774a0a6fa01f; 7 uncommitted: plugin/lib/sampo/doctor.py, plugin/skills/brainstorm/SKILL.md, plugin/skills/directions/SKILL.md, plugin/tests/test_brainstorm_skill.py, plugin/skills/brainstorm/references/procedure.md, plugin/skills/directions/references/procedure.md, plugin/tests/test_lean_skills.py
- touched since last checkpoint: plugin/skills/directions/SKILL.md
## Docs impact
none: the stubs and the procedure files describe themselves, and the caps are in doctor.py and test_lean_skills.py.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lean_skills` → ✗ exit 1 · Ran 8 tests in 12.3s (2 jobs, 16 at a time; slowest: LeanCap 0s, LeanStubs 0s; cpu 6.4 s) / FAILED (2 classes: test_lean_skills.LeanStubs, test_lean_skills.LeanCap) [ran] [tree 733059a860d6] [world c30dcdb9a4] (2026-11-22T06:28:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lean_skills` → ✗ exit 1 · Ran 8 tests in 30.8s (2 jobs, 16 at a time; slowest: LeanStubs 0s, LeanCap 0s; cpu 6.9 s; waited 21 s of 31 s wall for a slot (67%), 41 s summed over jobs) / FAILED (1 classes: test_lean_skills.LeanStubs) [ran] [tree 07b40dfb4022] [world c30dcdb9a4] (2026-11-22T06:31:09Z)
- (step 1) `python3 plugin/tests/run.py test_lean_skills` → exit 0 · Ran 8 tests in 9.5s (2 jobs, 16 at a time; slowest: LeanCap 0s, LeanStubs 0s; cpu 6.6 s) / OK [ran] [tree 3172b6bf56f5] [world c30dcdb9a4] (2026-11-22T06:32:20Z)
- (step 2) `python3 plugin/tests/run.py test_brainstorm_skill` → exit 0 · Ran 5 tests in 11.8s (3 jobs, 16 at a time; slowest: CanaryWarning 0s, Canary 0s, Grounding 0s; cpu 8.1 s) / OK [ran] [tree 3172b6bf56f5] [world c30dcdb9a4] (2026-11-22T06:32:36Z)
- (step 3) `python3 plugin/tests/run.py test_taste_ledger test_extras test_design_tokens` → exit 0 · Ran 60 tests in 153.6s (13 jobs, 16 at a time; slowest: Extract 2s, Palette 1s, Sources 1s; cpu 15.9 s; waited 142 s of 154 s wall for a slot (92%), 445 s summed over jobs); 9 more green in the cache / OK [ran] [tree 3172b6bf56f5] [world c30dcdb9a4] (2026-11-22T06:35:16Z)
- (step 4) `python3 plugin/tests/run.py test_doctor test_which` → exit 0 · Ran 219 tests in 243.3s (97 jobs, 16 at a time; slowest: ViewsRepair 10s, Fits 7s, LockProbe 7s; cpu 81.8 s; waited 222 s of 243 s wall for a slot (91%), 2942 s summed over jobs); 21 more green in the cache / OK [ran] [tree 3172b6bf56f5] [world c30dcdb9a4] (2026-11-22T06:39:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lean_skills test_brainstorm_skill` → exit 0 · Ran 5 tests in 16.9s (1 jobs, 16 at a time; slowest: LeanStubs 0s; cpu 8.2 s; waited 5 s of 17 s wall for a slot (31%), 5 s summed over jobs); 8 more green in the cache / OK [ran] [tree 936caee81f09] [world c30dcdb9a4] (2026-11-22T06:42:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lean_skills test_brainstorm_skill` → exit 0 · Ran 6 tests in 29.4s (1 jobs, 16 at a time; slowest: LeanStubs 0s; cpu 8.0 s; waited 20 s of 29 s wall for a slot (68%), 20 s summed over jobs); 8 more green in the cache / OK [ran] [tree b8a4d9d2d5da] [world c30dcdb9a4] (2026-11-22T06:50:05Z)
- (step 1) `python3 plugin/tests/run.py test_lean_skills` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 9 more green in the cache / OK [ran] [tree b8a4d9d2d5da] [world c30dcdb9a4] (2026-11-22T06:50:13Z)
- (audit intent) `re-read the brief's criteria against the round-1 fix diff` → skill stubs load the procedure on demand [tree b8a4d9d2d5da] (2026-11-22T06:52:08Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the fix commit` → nits fixed: 'before any step' wording, skill-relative path [tree b8a4d9d2d5da] (2026-11-22T06:52:08Z)
- (audit edge) `walked the new tests for empty, oversized and escape inputs` → heading test added; only playbooks over 8 KB, noted [tree b8a4d9d2d5da] (2026-11-22T06:52:08Z)
- (audit operator) `read the user-visible notes and refusals the change prints` → stub tells the reader where the body is [tree b8a4d9d2d5da] (2026-11-22T06:52:08Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → procedure.md paths are skill-relative [tree b8a4d9d2d5da] (2026-11-22T06:52:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lean_skills` → exit 0 · Ran 9 tests in 18.2s (2 jobs, 16 at a time; slowest: LeanStubs 0s, LeanCap 0s; cpu 6.7 s; waited 9 s of 18 s wall for a slot (52%), 12 s summed over jobs) / OK [ran] [tree c4ffd6d3692b] [world c30dcdb9a4] (2026-11-22T07:08:42Z)
- (ac 2) `python3 plugin/tests/run.py test_brainstorm_skill test_docs test_taste_ledger test_extras test_which test_doctor` → exit 0 · Ran 356 tests in 176.8s (136 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, ViewsRepair 10s, Fits 9s; cpu 104.2 s; waited 157 s of 177 s wall for a slot (89%), 2175 s summed over jobs); joined 11 (18 tests green in a run beside this one) / OK [ran] [tree c4ffd6d3692b] [world c30dcdb9a4] (2026-11-22T07:08:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c9185c68)` → as recorded before the merge, after lane tip 4c9185c68 [tree c4ffd6d3692b] (2026-11-22T07:08:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c9185c68)` → as recorded before the merge, after lane tip 4c9185c68 [tree c4ffd6d3692b] (2026-11-22T07:08:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c9185c68)` → as recorded before the merge, after lane tip 4c9185c68 [tree c4ffd6d3692b] (2026-11-22T07:08:42Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c9185c68)` → as recorded before the merge, after lane tip 4c9185c68 [tree c4ffd6d3692b] (2026-11-22T07:08:42Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c9185c68)` → as recorded before the merge, after lane tip 4c9185c68 [tree c4ffd6d3692b] (2026-11-22T07:08:42Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:21:50Z planned: it has criteria and steps
- 2026-11-22T06:21:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5601.builder.md
- 2026-11-22T06:26:55Z focused
- 2026-11-22T06:26:55Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:42:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:05:13Z merged worktree-agent-a7962774a0a6fa01f in merge train
- 2026-11-22T07:08:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T07:08:51Z done
- 2026-11-22T07:09:05Z committed 4c034332e (1 file)
- 2026-11-22T07:09:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7962774a0a6fa01f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5598 [PERFORMANCE M, active, 4 steps] Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
- T-5594 [PERFORMANCE M, planned, 5 steps] SubagentStart package for builders: the hook inlines the brief and base-check result,…
- T-5597 [PERFORMANCE M, active, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: Brainstorm and directions keep a lean SKILL.md stub, with their full steps in references/procedure.md and a doctor cap on each stub, so a compaction re-attaches less (T-5601).
TITLE: Lean SKILL.md stubs for brainstorm and directions, steps in references/procedure.md (T-5601)
LESSON: A skill body that a compaction re-attaches whole should be a stub with its steps read on demand, and the stub's size should be capped by doctor.
NUMBERS: resident skill text for brainstorm: 6813 → 1600 bytes (wc -c on SKILL.md); directions: 8852 → 2956 bytes (wc -c on SKILL.md, before the split).
DOCS: none: the stubs and the procedure files describe themselves, and the caps are in doctor.py and test_lean_skills.py.
## Notes
- [fact] Skills over 8 KB left alone: only playbooks (SKILL.md 9471 bytes; its index split is on T-5280). No other SKILL.md is over 8 KB; the next largest are genesis 6484 and ui-design 6450.
## Measurements
resident skill text for brainstorm: 6813 → 1600 bytes (wc -c on SKILL.md); directions: 8852 → 2956 bytes (wc -c on SKILL.md, before the split).
## Lessons
- A skill body that a compaction re-attaches whole should be a stub with its steps read on demand, and the stub's size should be capped by doctor.
## Plan gaps
- failed first: step 1 TEST first plugin/tests/test_lean_skills.py: for brainstorm and directions the SKILL.md is within t…
## Files touched
- plugin/tests/test_lean_skills.py
- plugin/skills/brainstorm/references/procedure.md
- plugin/skills/directions/references/procedure.md
- plugin/skills/brainstorm/SKILL.md
- plugin/tests/test_brainstorm_skill.py
- plugin/skills/directions/SKILL.md
- plugin/lib/sampo/doctor.py
