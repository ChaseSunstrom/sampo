---
id: T-8901
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:18:57Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Review skips draft pull requests
## Raw request
> FEATURE: Review skips draft pull requests
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: CodeRabbit and Copilot skip drafts. plugin/workflows/review.js has no isDraft gate; pr.py:53 reads isDraft for merges only.
> DONE-WHEN: a review target that is a draft PR is skipped with a one-line reason :: python3 plugin/tests/run.py test_workflows -k draft_skip
## Interpretation
Reading 1 (chosen): the review workflow (plugin/workflows/review.js) accepts a pull request as its target (a number, #N or a PR url); when that PR is a draft it stops after the Scope phase with a one-line skip reason and no reviewer is spawned, as CodeRabbit and Copilot do. Reading 2 (ruled out): gate the merge path in pr.py; pr.py:53 already refuses drafts for merges, and the request names review.js. Reading 3 (ruled out): skip any branch whose PR is draft inside the diff-only targets (range, task id, branch); a task's own builder branch has no PR, so only an explicit PR target is gated.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a PR target that is a draft returns confirmed [] and a one-line skipped note naming the PR, and no reviewer agent is called — verify with `python3 plugin/tests/run.py test_workflows -k draft_skip`
- [ ] a non-draft or non-PR target still runs the Review phase unchanged — verify with `python3 plugin/tests/run.py test_workflows -k draft_skip_passes`
## Non-goals
## Approach (options → choice → why)
Option 1: the Scope agent (haiku, already runs Bash) learns a PR target form, runs `gh pr view <n> --json isDraft,number`, returns two new schema fields (draft boolean, pr string) and the JS returns {target, confirmed: [], note: 'skipped: draft pull request #N'} before the Review phase; likely outcome: one agent call reused, no new cost on non-PR targets, testable by stubbing agent in node. Option 2: use-what-exists: call pr.py's isDraft read from the workflow; likely outcome: workflows are JS agents with no Python import path, so it would need a new sampo verb; more surface for one boolean. Option 3: do-less: only add a prompt line telling reviewers to skip drafts; fails if the model ignores it, and reviewers are already spawned (the cost the feature saves). Option 4: a separate pre-Scope haiku agent for the draft check; fails if it adds a call (cost x every review) for a case most targets do not hit. Choice 1 (80%): the Scope call already shells out and costs nothing extra, and the skip is deterministic JS on a schema field.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_workflows.py: class ReviewDraftSkip (node-gated) that wraps review.js as test_each_parses does, with stub agent/parallel/pipeline/phase/log; scope stub returns draft true and pr '7' -> assert note contains 'draft' and '#7', confirmed empty, zero reviewer calls (test_draft_skip_returns_note); scope stub with draft false -> pipeline is reached (test_draft_skip_passes_when_ready); see them red  <- CURRENT
2. [ ] Edit plugin/workflows/review.js: add a PR line to the Scope prompt (target #N, a number with a pull-request word, or a github pull url: gh pr view N --json isDraft,number, diff via gh pr diff N, set draft and pr) and add draft (boolean) and pr (string) to SCOPE required fields; after the no-files check add `if (scope.draft) return { target, confirmed: [], note: `skipped: draft pull request #${scope.pr}, review it when it is ready` }` placed before phase('Review')
3. [ ] Order the draft check before the empty-files check so an empty draft still reports the skip; update the meta whenToUse args text to mention a PR number; run python3 plugin/tests/run.py test_workflows to see all green (test_each_loads, test_each_parses included)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_workflows -k draft_skip` → ✗ exit 1 · run.py: no test matches test_workflows with -k draft_skip [ran] [world c30dcdb9a4] (2026-12-03T06:18:57Z)
- (ac 2) `python3 plugin/tests/run.py test_workflows -k draft_skip_passes` → ✗ exit 1 · run.py: no test matches test_workflows with -k draft_skip_passes [ran] [world c30dcdb9a4] (2026-12-03T06:18:57Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
