---
id: T-3859
type: FEATURE
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T06:05:50Z
updated: 2026-12-04T00:13:40Z
builder: 2026-12-03T05:49:34Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-111
lane_branch: worktree-wf_315d858f-8c5-111
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T07:57:33Z
plan0_scope: []
lane_started: 2026-12-03T08:00:19Z
reviewed_tip: 18749f66cefa46f2be7324543f9da45ed5adc3fc
ptier: normal
ptier_why: agent-driving prose: plugin/skills/brainstorm/references/procedure.md
accepted_tip: 18749f66cefa46f2be7324543f9da45ed5adc3fc
accepted_at: 1796343220.8
lane_stop: refused 2026-12-03T13:45:20Z
lane_stop_tip: 9ea7e47e0bd606aa1747c7a19f451691a9557f68
---
# Sampo drafts skills from its own history, unasked: sampo repeats grows from repeated…
## Raw request
> Sampo drafts skills from its own history, unasked: sampo repeats grows from repeated commands to repeated procedures (the same multi-step sequence across tasks: hand closes, train triage, README visuals) and token-heavy turns, and drafts a skill for each, admitted only after an ablation eval shows it helps; brainstorm packs list 'package it as a skill' as an answer, so skills come up in every brainstorm. Why it never came up (user 2026-11-08: 'how come with everything Sampo has done, it never came up to create skills'): repeats only suggests scripts, aliases and gates; past brainstorm skill ideas were all about routing third-party skills; nothing measured skill use.
## Interpretation
Reading 1 (chosen): tonight's slice of 'Sampo drafts skills unasked': (a) `sampo repeats --sequences --forge` turns each repeated multi-call routine (T-3921 sequences) into a SKILL.md draft in research/ plus a sibling SKILL.json held-out briefs skeleton, filed once as a captured task whose criterion is that `sampo playbooks eval <draft> --real --ablate` shows lift > 0 before the skill moves into the repo (admission by ablation); (b) the brainstorm procedure names 'package it as a skill' as an answer for a repeated multi-step procedure and points at that verb, so every brainstorm raises skills. Reading 2 (ruled out for tonight): also detect token-heavy turns and measure skill use end to end. Ruled out because skill-use measurement is T-10157 and T-9961, token-heavy turns need a new transcript reader, and together they make it L; the builder captures token-heavy turns as a follow-up. Repeats already suggests skills for repeated task steps (forge) and playbooks eval/--ablate exist, so this adds only the routine source, the briefs skeleton, the admission criterion and the brainstorm line.
## Assumptions (confidence)
## Acceptance criteria
- [ ] `sampo repeats --sequences --forge` writes a SKILL.md draft and a SKILL.json briefs skeleton per repeated routine under research/, redacted, and files one captured task per draft whose criterion names the `sampo playbooks eval ... --real --ablate` lift > 0 admission, a second run files nothing new, and a dismissed routine is skipped — verify with `python3 plugin/tests/run.py test_repeats -k ForgeSequences`
- [ ] the brainstorm procedure's grounding or scoring step lists 'package it as a skill' as an answer for a repeated multi-step procedure and names `sampo repeats --sequences --forge` — verify with `python3 plugin/tests/run.py test_brainstorm_skill -k SkillAnswer`
## Non-goals
## Approach (options → choice → why)
Option 1: extend forge(p) in plugin/lib/sampo/repeats.py with sequences=True (CLI: `repeats --sequences --forge`): for each routine from sequences(p) file('skill', ...) a SKILL.md draft (redacted, name/description frontmatter, the routine's calls and example as the procedure) plus SKILL.json briefs skeleton; the filed task's AC names the playbooks eval admission. likely outcome: reuses file(), capture_once dedupe and redaction, about 60 lines, offline and deterministic. Option 2: use-what-exists: only add the brainstorm line and tell users to run repeats --sequences then hand-write skills. likely outcome: no draft and no admission gate, so the user's miss ('skills never came up') stays half open. Option 3: do-less: only the brainstorm procedure line. fails if: nothing drafts a skill from history, which is the request's core. Option 4: run the --real ablation inside forge before filing. fails if: it spends model budget on every run, needs the no-Claude-benchmark rule lifted, and makes forge non-deterministic and slow. Choice 1 (80%): drafting is deterministic and cheap, admission stays an explicit eval criterion on the filed task, and the brainstorm line makes skills come up each time.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py; past FIXes T-10000, T-10048, T-10053, T-10254, T-10286.
## Execution prompt
## Steps
1. [ ] Write failing tests: class ForgeSequences in plugin/tests/test_repeats.py (reuse Sequences.write/routine; two sessions of the same routine; assert SKILL.md and SKILL.json exist, redacted of home paths, one task each with the eval criterion, second run empty, dismissed key skipped, plain --forge without --sequences unchanged) and class SkillAnswer in plugin/tests/test_brainstorm_skill.py  <- CURRENT
2. [ ] Implement forge(p, sequences=False) in plugin/lib/sampo/repeats.py: for each routine from sequences(p)['sequences'] call file() with a routine key, a SKILL.md draft body, a SKILL.json briefs skeleton written beside it and the admission criterion in the task; add the --sequences handling to the --forge branch of cmd_repeats and update the --forge help string in plugin/lib/sampo/cli.py
3. [x] Add the 'package it as a skill' line to step 4 or 5 of plugin/skills/brainstorm/references/procedure.md (keep SKILL.md stub unchanged, check the skills size ratchet), then run test_repeats, test_brainstorm_skill and test_lean_skills, add a CHANGELOG.md line, and capture token-heavy-turn detection as a follow-up with sampo capture --source discovered
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_repeats -k ForgeSequences` → ✗ exit 1 · run.py: no test matches test_repeats with -k ForgeSequences [ran] [world c30dcdb9a4] (2026-12-03T05:48:47Z)
- (ac 2) `python3 plugin/tests/run.py test_brainstorm_skill -k SkillAnswer` → ✗ exit 1 · run.py: no test matches test_brainstorm_skill with -k SkillAnswer [ran] [world c30dcdb9a4] (2026-12-03T05:48:47Z)
- (ac 1) `python3 plugin/tests/run.py test_repeats -k ForgeSequences` → ✗ exit 1 · Ran 12 tests in 46.8s (1 jobs, 14 at a time; slowest: ForgeSequences 6s; cpu 7.4 s) / FAILED (1 classes: test_repeats.ForgeSequences) [ran] [tree 7fdd08373102] [world c30dcdb9a4] (2026-12-03T08:08:17Z)
- (ac 2) `python3 plugin/tests/run.py test_brainstorm_skill -k SkillAnswer` → ✗ exit 1 · Ran 1 tests in 49.4s (1 jobs, 14 at a time; slowest: SkillAnswer 0s; cpu 1.7 s; waited 39 s of 49 s wall for a slot (78%), 39 s summed over jobs) / FAILED (1 classes: test_brainstorm_skill.SkillAnswer) [ran] [tree 7fdd08373102] [world c30dcdb9a4] (2026-12-03T08:16:17Z)
- (ac 1) `python3 plugin/tests/run.py test_repeats -k ForgeSequences` → exit 0 · Ran 12 tests in 41.2s (1 jobs, 14 at a time; slowest: ForgeSequences 10s; cpu 3.1 s; waited 20 s of 41 s wall for a slot (49%), 20 s summed over jobs) / OK [ran] [tree 7c1c8901e21d] [world c30dcdb9a4] (2026-12-03T08:29:43Z)
- (step 3) `python3 plugin/tests/run.py test_repeats -k ForgeSequences` → exit 0 · Ran 12 tests in 41.2s (1 jobs, 14 at a time; slowest: ForgeSequences 10s; cpu 3.1 s; waited 20 s of 41 s wall for a slot (49%), 20 s summed over jobs) / OK [ran] [tree 7c1c8901e21d] [world c30dcdb9a4] (2026-12-03T08:29:43Z)
- (audit intent) `builder self-review at tip 9ea7e47e0b; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → ForgeSequences (12 ok) and SkillAnswer (1 ok): both criteria met, forge writes SKILL.md plus SKILL.json per routine, eval-lift criterion, idempotent, dismissed skipped [tree 7c1c8901e21d] (2026-12-03T12:49:26Z)
- (audit adversary) `builder self-review at tip 9ea7e47e0b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read repeats.py diff: drafts go through redact/redact_local, slug and kebab keep paths inside research/, side file name fixed, files chmod 0644, task text defanged; no guard code touched; no T-3859 secfindings [tree 7c1c8901e21d] (2026-12-03T12:49:27Z)
- (audit edge) `builder self-review at tip 9ea7e47e0b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_left_out+test_docs 127 ok, test_run EnvClassified ok; second run files nothing, dismissed key skipped, plain --forge unchanged, --days range checked [tree 7c1c8901e21d] (2026-12-03T12:49:28Z)
- (audit intent) `builder self-review at tip 9ea7e47e0b; lead check: trunk merged (2108e7227a), criteria re-run in the lane` → ForgeSequences 12 ok, SkillAnswer 1 ok: forge writes SKILL.md and SKILL.json per routine, eval-lift criterion, idempotent, dismissed skipped [tree 6445d9942779] (2026-12-03T13:08:13Z)
- (audit adversary) `builder self-review at tip 9ea7e47e0b; lead check: trunk merged, criteria re-run in the lane` → read repeats.py diff: drafts redacted, paths kept inside research/, fixed side file name, task text defanged; no guard code touched; no T-3859 secfindings [tree 6445d9942779] (2026-12-03T13:08:14Z)
- (audit edge) `builder self-review at tip 9ea7e47e0b; lead check: trunk merged, criteria re-run in the lane` → second run files nothing, dismissed key skipped, plain --forge unchanged (ForgeSequences 12 ok) [tree 6445d9942779] (2026-12-03T13:08:14Z)
- (audit intent) `builder self-review at tip 2108e7227a; lead check: trunk merged (tip 18749f66ce), criteria and repo-shape re-run in the lane` → test_repeats -k ForgeSequences OK (12 tests), test_brainstorm_skill -k SkillAnswer OK; diff matches both criteria [tree 95c1fecc4448] (2026-12-04T00:13:32Z)
- (audit adversary) `builder self-review at tip 2108e7227a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read repeats.py/cli.py diff: no guard code; paths under research/ via slug, key shlex-quoted, draft redacted and side file defanged via file(), days range-checked; no hole [tree 95c1fecc4448] (2026-12-04T00:13:32Z)
- (audit edge) `builder self-review at tip 2108e7227a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_docs test_left_out test_fast_equiv OK (234 tests); second run files nothing, dismissed skipped, plain --forge unchanged [tree 95c1fecc4448] (2026-12-04T00:13:32Z)
## Log
- 2026-11-08T06:05:50Z created
- 2026-12-03T05:49:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3859.builder.md
- 2026-12-03T07:57:33Z focused
- 2026-12-03T07:57:33Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T07:59:51Z focused
- 2026-12-03T13:45:16Z left out of a merge train: its merge turns the repo-shape classes red (test_private_terms.Unreadable, test_train.ExcuseSitesKnownRed)
- 2026-12-03T13:45:20Z land: parked: its merge turns the repo-shape classes red (test_private_terms.Unreadable, test_train.ExcuseSitesKnownRed)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-11-30: [confidence: 80%] Eight routine keys dismissed as not worth a command (T-8447)
- similar finished tasks took 3–7 steps
