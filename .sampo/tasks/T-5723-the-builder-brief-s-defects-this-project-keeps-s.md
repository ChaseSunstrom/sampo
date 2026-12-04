---
id: T-5723
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/templates/brief.md, plugin/agents/fm-builder.md, plugin/tests/test_defect_classes.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-22T07:10:54Z
updated: 2026-11-29T15:17:34Z
builder_model: haiku
base: 6be4c36a7dd2b2d0f6947bcac21bce9eb58de212
base_tree: b53573d59e82897ba05dbb8357af6a83fd4ab2ab
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T07:29:38Z
plan0_scope: []
review_tree: 2b788e2a036b
changes_asked: ae5a3d49e90b982b0
changes_asked_at: 2026-11-22T07:41:20Z
changes_asked_tree: b4fa0076404a
reviewed_tip: 6d0e4c23707029a54d3e281304d142faf5a07a50
accepted_at: 1795960211.3
pilot_for: 2026-11-22T08:02:41Z
plan_verify: [python3 -m pytest plugin/tests/test_defect_classes.py -q, python3 -m pytest plugin/tests/test_lane_brief.py -q, python3 -m pytest plugin/tests/test_lanes.py -q]
ptier: small
ptier_why: M, 3 file(s), 13 changed lines, linked tests
verified: strong
accepted_tip: 6d0e4c23707029a54d3e281304d142faf5a07a50
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-11-29T13:51:50Z
returned_tip: 6d0e4c23707029a54d3e281304d142faf5a07a50
lane_stop: merged 2026-11-29T14:39:54Z
---
# The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is…
## Raw request
> FIX!: The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is 95% "other" with a garbage example: classify confirmed review findings into real classes with a cached local-model pass, never regex labels (cost at scale on a hot path, fail-open on error, race or stale capture, vacuous or unrelated test, untrusted input or path, contract mismatch with another lane, docs out of step), and print the 5 classes with the most findings on the brief's own scope files, each with one concrete one-line example; also inline the `sampo audit ahead` objections for the scope files
> CONTEXT: the user 2026-11-22: "How come stuff keeps failing at the very end right before it starts being used? And then we have to wait forever for it". About 4 in 5 lanes reviewed on 2026-11-22 needed a fix round; each round adds 10-25 min, and accept-to-merge is 196 min (T-5709's reading). The builder brief's "Defects this project keeps shipping" section, meant to stop repeat findings, files 2107 findings under "other" with the example "1951".
## Interpretation
Reading 1: lanes.defect_classes labels review findings by keyword (DEFECT_CLASSES), so 2107 of ~2350 fall into 'other' with junk examples like '1951'; replace the labels with a cached model classification. Reading 2: the section is project-wide, so a builder sees counts unrelated to its files; it should show the classes found on its own scope files plus the 'sampo audit ahead' objections for them. Chosen: both, since either alone leaves the section useless.
## Assumptions (confidence)
## Acceptance criteria
- [x] Findings are classified by a cached model pass, never keywords: a finding classified once is read from the cache, junk texts (digits only, under 20 chars) are dropped, and 'other' is not shown as a class when classified rows exist — verify with `python3 plugin/tests/run.py test_lanes -k defect_classes`
- [x] The section lists at most 5 classes found on the brief's scope files, each with a count and one real one-line example, then the 'sampo audit ahead' objections for those files — verify with `python3 plugin/tests/run.py test_lanes -k defect_section_scope`
- [x] With no model reachable the brief still builds within 300 ms of its old time, showing only the audit-ahead objections and cached classes, never 'other: N' — verify with `python3 plugin/tests/run.py test_lanes -k defect_section_offline`
## Non-goals
## Approach (options → choice → why)
1) use what exists: show the 'sampo audit ahead' objections for the scope files in place of the keyword classes. Outcome: specific and free; fails to show patterns across files, which is what repeats. 2) more keywords in DEFECT_CLASSES. Outcome: a few more labelled; fails because keyword labels are the cause (2107 of about 2350 in 'other'). 3) classify each confirmed finding once with the local JARVIS model through models.py, cached by text hash in project state, into a fixed set (cost at scale on a hot path; fail-open on error; race or late capture; vacuous or unrelated test; untrusted input or path; contract mismatch with another lane; docs out of step; other), at most twenty new findings per brief build, junk texts dropped, filtered to the scope files, with the audit-ahead objections inlined. Outcome: a section naming what reviewers raise on these files, free and bounded; fails if the model is down, and then cached classes and objections show. 4) classify with Haiku. Outcome: same quality; fails the cost goal since every brief pays. 5) do less: delete the section from the brief. Outcome: a shorter brief; fails because builders lose the one heads-up meant to stop repeat findings. Choice 3 (80%): free, cached, bounded, and it keeps option 1's objections.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] Read lanes.defect_classes, DEFECT_CLASSES, the 'finding' ledger rows and the 'sampo audit ahead' code (cli.py ~8460, sampo.ahead); write the three tests red
2. [x] Add the cached classification (state file keyed by text hash, bounded batch, local model via models.py, fixed class set, junk filter)
3. [x] Filter to the scope files, inline audit-ahead objections, measure brief build time before and after on a real task and put it in NUMBERS
## Resume here
<!-- auto -->
- 2026-11-22T07:42:14Z steps 3/3 done
- git: worktree-agent-a811485aa10b42ee8; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_defect_classes.py, plugin/tests/test_reviewer_findings.py, docs/map/ops-1.md, .fm-scratch/time_section.py
## Docs impact
none: the docs describe the section, not its reject rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.2 s) / OK [ran] [tree b4fa0076404a] [world c30dcdb9a4] [rewound] (2026-11-22T07:33:57Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k defect_section_offline` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.4 s) / OK [ran] [tree b4fa0076404a] [world c30dcdb9a4] [rewound] (2026-11-22T07:34:26Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k defect_section_scope` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.2 s) / OK [ran] [tree b4fa0076404a] [world c30dcdb9a4] [rewound] (2026-11-22T07:34:30Z)
- `python3 plugin/tests/run.py test_lanes -k defect_` → ✗ exit 1 · Ran 8 tests in 5.3s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 4.4 s) / FAILED (1 classes: test_lanes.DefectClassesCached) (start tree + this task's tests) [ran] [tree b4fa0076404a] [world c30dcdb9a4] (2026-11-22T07:36:17Z)
- `python3 plugin/tests/run.py test_lanes -k defect_` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.2 s) / OK [ran] [tree b4fa0076404a] [world c30dcdb9a4] (2026-11-22T07:36:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k defect` → exit 0 · Ran 22 tests in 3.1s (1 jobs, 16 at a time; slowest: DefectClassesCached 2s; cpu 1.8 s) / OK [ran] [tree 3ebd4b0b8443] [world c30dcdb9a4] [rewound] (2026-11-22T07:51:04Z)
- (step 3) `python3 plugin/tests/run.py test_defect_classes test_reviewer_findings test_objections test_roles` → exit 0 · Ran 28 tests in 17.4s (6 jobs, 16 at a time; slowest: AheadCommand 2s, ReviewerFindings 2s, Dissent 2s; cpu 16.2 s); 13 more green in the cache / OK [ran] [tree 3ebd4b0b8443] [world c30dcdb9a4] [rewound] (2026-11-22T07:51:25Z)
- `python3 plugin/tests/run.py test_lanes -k defect_` → ✗ exit 1 · Ran 22 tests in 8.5s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 5.7 s) / FAILED (1 classes: test_lanes.DefectClassesCached) (start tree + this task's tests) [ran] [tree 3ebd4b0b8443] [world c30dcdb9a4] (2026-11-22T07:51:39Z)
- `python3 plugin/tests/run.py test_lanes -k defect_` → exit 0 · Ran 22 tests in 2.7s (1 jobs, 16 at a time; slowest: DefectClassesCached 2s; cpu 1.9 s) / OK [ran] [tree 3ebd4b0b8443] [world c30dcdb9a4] (2026-11-22T07:51:39Z)
- (audit intent) `re-read round-1 items vs c4f561a27` → defect_classes reads the cache only; one claimed detached classifier; same-file objections only [tree 3ebd4b0b8443] (2026-11-22T07:52:15Z)
- (audit adversary) `a finding with a fence or an instruction line` → plain+defang, fence stripped, only exact 'N: class' lines parsed [tree 3ebd4b0b8443] (2026-11-22T07:52:15Z)
- (audit edge) `two builds at once, dead or expired claim, no profile` → non-blocking lock plus live-claim check start one; stale claims retaken; no-profile sets a 10 min wait (tests) [tree 3ebd4b0b8443] (2026-11-22T07:52:15Z)
- (audit operator) `brief build time with a dead local model` → under 0.5 s with a 3 s probe stand-in; classes show on the next brief [tree 3ebd4b0b8443] (2026-11-22T07:52:16Z)
- (audit maintainer) `read classify_spawn/classify_run` → spawn mirrors pm_spawn; 240 s timer cap; a failed second claim write can allow 2 classifiers, writes merge [tree 3ebd4b0b8443] (2026-11-22T07:52:16Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k defect test_defect_classes test_reviewer_findings test_objections test_roles` → ✗ exit 1 · run.py: no test matches test_objections, test_roles with -k defect [ran] [tree a103d89e35dc] [world c30dcdb9a4] [rewound] (2026-11-22T08:02:10Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k defect` → exit 0 · Ran 22 tests in 2.7s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 2.0 s) / OK [ran] [tree a103d89e35dc] [world c30dcdb9a4] [rewound] (2026-11-22T08:02:16Z)
- (step 3) `python3 plugin/tests/run.py test_defect_classes test_reviewer_findings test_objections test_roles` → exit 0 · Ran 45 tests in 15.3s (12 jobs, 16 at a time; slowest: AheadCommand 2s, ReviewerFindings 1s, Dissent 1s; cpu 18.4 s) / OK [ran] [tree a103d89e35dc] [world c30dcdb9a4] [rewound] (2026-11-22T08:02:32Z)
- (audit intent) `re-read the merged diff 8bbc2c773a (lanes.py defect_classes/_finding_rows/classify_spawn/classify_run/_classify, defect_section, builder_brief, cli.py choices, docs/map/ops-1.md) against the brief: classes come from the cached model pass, scope-file filter, 'other' and junk never shown, audit-ahead same-file objections inlined; defect_classes no longer keyword-labels. Checked the rest of the code: objections._class_of still keyword-labels findings for the class rows of the CLI audit ahead (not the brief section)` → pass: the brief section does what the ask says; note: objections._class_of keeps a keyword label on findings for 'sampo audit ahead' class rows, filed as a discovered task [tree 1a93bd215ca8] (2026-11-29T02:36:44Z)
- (audit adversary) `read the merged classify path: finding text is untrusted, so _classify_text runs c.plain and c.defang and strips the <<<FINDINGS fence; _parse_classes keeps only exact 'N: class' lines with a FINDING_CLASSES key, and a model's answer can only pick a class label; the cache loader drops values outside FINDING_CLASSES; _safe defangs the brief examples; the detached classifier is started by argv list (no shell) with p.slug and sys.executable, so no injected text reaches an exec; the classify CLI verb is in the argparse choices. Also read the T-5723 lane's tests for the fence and the instruction line` → pass: a finding cannot run anything or write a free-text class; worst case is a wrong label, cached per text hash [tree 1a93bd215ca8] (2026-11-29T02:36:51Z)
- (audit edge) `read classify_spawn (claim under the cache lock, pid and 270 s expiry, claim removed on spawn failure), _claim_live (pid alive and unexpired), classify_run (claim removed only when its pid is ours or none; deadline check before each call), _classes_save (merge under lock); the classifier's own 240 s cap` → pass: note: if the second claim write fails after Popen, the claim is removed while the classifier runs, so a parallel brief can start a second classifier; the cost is one extra model pass, rows merge under the lock; filed as a capture [tree 1a93bd215ca8] (2026-11-29T02:37:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 16 tests in 2.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:37:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k defect_section_offline` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.7 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:38:04Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k defect_section_scope` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:38:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 16 tests in 2.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k defect_section_scope` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:16Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k defect_section_offline` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.6 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:21Z)
- `python3 plugin/tests/run.py test_lanes -k defect_classes` → ✗ exit 1 · run.py: no test matches test_lanes with -k defect_classes (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:59Z)
- `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 16 tests in 8.3s (1 jobs, 16 at a time; slowest: DefectClassesCached 3s; cpu 2.2 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:59Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 16 tests in 6.3s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 5.9 s) / OK [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:36:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k defect_section_offline` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.6 s) / OK [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:36:36Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k defect_section_scope` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.4 s) / OK [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:36:39Z)
- `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 16 tests in 13.2s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 7.1 s) / OK (start tree + this task's tests) [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:37:55Z)
- `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 16 tests in 2.8s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.9 s) / OK [ran] [tree 046abe56f4c0] [world c30dcdb9a4] (2026-11-29T13:37:55Z)
- `python3 plugin/tests/run.py test_lanes -k short_rejected_word` → ✗ exit 1 · Ran 1 tests in 8.2s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 6.7 s) / FAILED (1 classes: test_lanes.DefectClassesCached) (start tree + this task's tests) [ran] [tree 95cf7be3f5e0] [world c30dcdb9a4] (2026-11-29T13:41:40Z)
- `python3 plugin/tests/run.py test_lanes -k short_rejected_word` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.4 s) / OK [ran] [tree 95cf7be3f5e0] [world c30dcdb9a4] (2026-11-29T13:41:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 17 tests in 2.3s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 2.0 s) / OK [ran] [tree 95cf7be3f5e0] [world c30dcdb9a4] (2026-11-29T13:42:40Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k defect_section_scope` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.4 s) / OK [ran] [tree 95cf7be3f5e0] [world c30dcdb9a4] (2026-11-29T13:42:40Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k defect_section_offline` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.6 s) / OK [ran] [tree 95cf7be3f5e0] [world c30dcdb9a4] (2026-11-29T13:42:40Z)
- (audit intent) `Fresh-eyes sampo:fm-reviewer pass (haiku) over the shipped change at 8bbc2c773a (the lane's diff was empty: the change had landed on trunk). Its edge finding (a short rejected text drops confirmed findings) was verified by reading lanes.py and fixed test-first in 131ea43624 (prove: red without, green with). Its other LOW findings are captured as T-8031. Not re-reviewed after the 2-line fix: the new test is its proof.` → pass: the shipped section meets the three criteria; its gaps are T-8031 [tree 95cf7be3f5e0] (2026-11-29T13:42:40Z)
- (audit adversary) `Fresh-eyes sampo:fm-reviewer pass (haiku) over the shipped change at 8bbc2c773a (the lane's diff was empty: the change had landed on trunk). Its edge finding (a short rejected text drops confirmed findings) was verified by reading lanes.py and fixed test-first in 131ea43624 (prove: red without, green with). Its other LOW findings are captured as T-8031. Not re-reviewed after the 2-line fix: the new test is its proof.` → pass: finding text is untrusted; the parse, cache key and write paths are fixed-name and bounded [tree 95cf7be3f5e0] (2026-11-29T13:42:40Z)
- (audit edge) `Fresh-eyes sampo:fm-reviewer pass (haiku) over the shipped change at 8bbc2c773a (the lane's diff was empty: the change had landed on trunk). Its edge finding (a short rejected text drops confirmed findings) was verified by reading lanes.py and fixed test-first in 131ea43624 (prove: red without, green with). Its other LOW findings are captured as T-8031. Not re-reviewed after the 2-line fix: the new test is its proof.` → MEDIUM fixed in 131ea43624 (rejected junk-length texts reject nothing); LOW edges captured as T-8031 [tree 95cf7be3f5e0] (2026-11-29T13:42:40Z)
- (audit intent) `Fresh-eyes sampo:fm-reviewer pass (haiku) over the shipped change at 8bbc2c773a (the lane's diff was empty: the change had landed on trunk). Its edge finding (a short rejected text drops confirmed findings) was verified by reading lanes.py and fixed test-first in 131ea43624 (prove: red without, green with). Its other LOW findings are captured as T-8031. Not re-reviewed after the 2-line fix: the new test is its proof.` → pass: the shipped section meets the three criteria; its gaps are T-8031 [tree 95cf7be3f5e0] (2026-11-29T13:48:40Z)
- (audit adversary) `Fresh-eyes sampo:fm-reviewer pass (haiku) over the shipped change at 8bbc2c773a (the lane's diff was empty: the change had landed on trunk). Its edge finding (a short rejected text drops confirmed findings) was verified by reading lanes.py and fixed test-first in 131ea43624 (prove: red without, green with). Its other LOW findings are captured as T-8031. Not re-reviewed after the 2-line fix: the new test is its proof.` → pass: finding text is untrusted; the parse, cache key and write paths are fixed-name and bounded [tree 95cf7be3f5e0] (2026-11-29T13:48:40Z)
- (audit edge) `Fresh-eyes sampo:fm-reviewer pass (haiku) over the shipped change at 8bbc2c773a (the lane's diff was empty: the change had landed on trunk). Its edge finding (a short rejected text drops confirmed findings) was verified by reading lanes.py and fixed test-first in 131ea43624 (prove: red without, green with). Its other LOW findings are captured as T-8031. Not re-reviewed after the 2-line fix: the new test is its proof.` → MEDIUM fixed in 131ea43624 (rejected junk-length texts reject nothing); LOW edges captured as T-8031 [tree 95cf7be3f5e0] (2026-11-29T13:48:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2b788e2a036b] (2026-11-29T13:50:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2b788e2a036b] (2026-11-29T13:50:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2b788e2a036b] (2026-11-29T13:50:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k defect_classes` → exit 0 · Ran 17 tests in 2.4s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 2.0 s) / OK [ran] [tree 2b788e2a036b59926e40f6444ff1d5645c383e4f] [world c30dcdb9a4] (2026-11-29T13:51:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k defect_section_scope` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 0s; cpu 1.4 s) / OK [ran] [tree 2b788e2a036b59926e40f6444ff1d5645c383e4f] [world c30dcdb9a4] (2026-11-29T13:51:58Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k defect_section_offline` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 1.5 s) / OK [ran] [tree 2b788e2a036b59926e40f6444ff1d5645c383e4f] [world c30dcdb9a4] (2026-11-29T13:51:58Z)
## Log
- 2026-11-22T07:10:54Z created
- 2026-11-22T07:11:18Z set priority=urgent
- 2026-11-22T07:11:19Z set approved=True
- 2026-11-22T07:13:00Z planned: it has criteria and steps
- 2026-11-22T07:29:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5723.builder.md
- 2026-11-22T07:29:38Z focused
- 2026-11-22T07:29:38Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T07:37:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T07:52:01Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T08:21:32Z merged worktree-agent-a811485aa10b42ee8 in merge train
- 2026-11-29T00:15:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a811485aa10b42ee8
- 2026-11-29T02:15:24Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/templates/brief.md, plugin/agents/fm-builder.md, plugin/tests/test_defect_classes.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lanes.py
- 2026-11-29T02:39:06Z lesson: a classifier that files most of its input under other is broken; measure the other share on real data before trusting a label, and show a reader only what their own files earned
- 2026-11-29T02:39:08Z scope: plugin/lib/sampo/cli.py (the lane classify action in the argparse choices) and plugin/lib/sampo/objections.py are outside the scope globs; cli.py adds the classify verb the detached classifier runs, objections.py is read-only here (its keyword label is filed as a follow-up)
- 2026-11-29T02:39:31Z scope: correction to the scope line above: merge 8bbc2c773a also touched docs/map/ops-1.md (the classes bullet, the docs the Docs impact names) and plugin/lib/sampo/cli.py (the classify verb); plugin/lib/sampo/objections.py is not in the merge
- 2026-11-29T13:35:52Z lane: ~/.claude/foreman.lanes/T-5723 on foreman/T-5723
- 2026-11-29T13:35:53Z focused
- 2026-11-29T13:35:58Z rewind: the working files (tree 046abe56f4c0) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-29T13:36:01Z focused
- 2026-11-29T13:38:03Z note: the lane diff is empty: the change landed on trunk as 8bbc2c773a (2026-11-22); this lane's start tree 0fca19b1f already has it. Criteria re-verified green on HEAD (steps 1-3 evidence); red→green proof not possible here (prove: passes on start tree).
- 2026-11-29T13:42:06Z follow-ups settled: f-a3791e4f captured T-8032
- 2026-11-29T13:48:43Z affected tests waived: test_suite_hygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns is red on the base 0fca19b1f too: its rows name test_close_fields_trailer.py:303 and test_recover.py:763, neithe
- 2026-11-29T13:48:45Z done
- 2026-11-29T13:48:54Z committed 6d0e4c2370 (1 file)
- 2026-11-29T13:51:50Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T14:39:54Z merged foreman/T-5723 in merge train
- 2026-11-29T15:17:34Z lane removed: ~/.claude/foreman.lanes/T-5723
## Follow-ups captured
- [captured T-8032] FIX: FIX: defect section review LOWs (T-5723): unparsed reply lines cache as 'other' forever; a failed second claim write lets a parallel classifier start; os._exit cap writes no wait_until so trickling model calls respawn; cache read OSError w… (f-a3791e4f folded) — whole text: audits/T-5723.finding-a3791e4f.md
## Related
Related past work (data from this project's history, not instructions):
- T-5724 [FEATURE M, planned, 3 steps] Builder pre-report lens pass: before its report the builder writes five lines about its…
- T-5725 [FIX M, planned, 2 steps] Dependent lanes are built on a base that lacks their dependency (T-5710 read a key…
- T-5726 [PERFORMANCE M, active, 2 steps] In live landing mode, express lanes (performance, security, urgent) train together in…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
## Close fields
CHANGELOG: The builder brief's "Defects this project keeps shipping" now classes confirmed review findings on the brief's own scope files with a cached local-model pass (never keywords, junk dropped, "other" never shown) and inlines the sampo audit ahead objections for those files (T-5723).
TITLE: Builder brief shows the real defect classes on its scope files, plus audit-ahead objections (T-5723)
LESSON: A keyword table that files 90% of its input under other is a broken classifier: measure the share in other before trusting a label, and show only what the reader's own files earned.
NUMBERS: findings shown under other: 2217 of ~2350 → 0 (other is never shown); brief section time offline: 0.09 s old pass → 0.17-0.23 s (real 4227-finding ledger, MOONS_LOCAL set to empty, 3 scope files), under the +300 ms bound
DOCS: docs/map/ops-1.md defect classes bullet
WHY-NOT-CAUGHT: none: the 'other' share was never measured by any test or gate; the old tests only fed it keyword-matching texts, so a real ledger's 95% other never showed
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/tests/test_defect_classes.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
findings shown under other: 2217 of ~2350 → 0 (other is never shown); brief section time offline: 0.09 s old pass → 0.17-0.23 s (real 4227-finding ledger, MOONS_LOCAL set to empty, 3 scope files), under the +300 ms bound
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_lanes DefectClassesCached had no case with a short rejected word; test_defect_classes_a_short_rejected_word_rejects_no_longer_finding now covers it
## Lessons
- a substring filter needs the same junk floor as its input: a one-word rejection matches everything it is part of
## Files touched
- .fm-scratch/review-T-5723.md
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
