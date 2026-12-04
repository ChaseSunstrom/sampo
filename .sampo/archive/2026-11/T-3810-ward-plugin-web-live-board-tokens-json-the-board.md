---
id: T-3810
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T02:25:45Z
updated: 2026-11-08T08:04:58Z
base: 40af235237fe0070ccea6df3b5d34b90714b73e3
base_tree: 3e966a992e0561642855c18f8cf79bf1b8177cd8
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T02:26:14Z
plan0_scope: []
lane_stop: merged 2026-11-08T02:51:33Z
lane_verified: cf502ccf83f955af9239a092d563cbdf15f9d967
verified: strong
---
# Ward: plugin/web/live/board-tokens.json (the Board's design tokens: colours, sizes) is…
## Raw request
> Ward: plugin/web/live/board-tokens.json (the Board's design tokens: colours, sizes) is refused as a credential, so the 19:59 train left T-3701 out ('the guard refuses … (credentials)'); the design-token exemption knows only design/, themes/, styles/ and ui/ folders: a web asset folder (web, www, static, assets, public, css, scss, frontend, client) holds design tokens too, and nothing served from one is a secret
## Interpretation
A design-token file in a web asset folder (plugin/web/live/board-tokens.json, static/css/tokens.json) is written without a credentials refusal; tokens.json at a repo root or under ~/.config still is.
## Assumptions (confidence)
## Acceptance criteria
- [x] web-asset design tokens pass, auth-looking tokens files are still refused — verify with `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials`
## Non-goals
- Reading a file's content to tell design tokens from auth tokens.
## Approach (options → choice → why)
1. Widen the design-folder list with web asset folders.
2. Judge a tokens file by its content when it is known (Write's content, the lane tip's blob): exact, but the guard reads no content today and the train's check passes none.
3. Rename board-tokens.json: fixes one file, not the next.

Choice 1 (85%): one regex at the rule's only site; a served folder holds no secret by intent.
## Risks and rollback
## Execution prompt
## Steps
1. [x] web asset folders count as design folders; tests both ways
## Resume here
## Docs impact
none: a guard rule's reach
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / FAILED (1 classes: test_guard.ScratchNames) [ran] [tree 116f793d0a1b] [world 3c28630d6b] (2026-11-08T02:26:24Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / OK [ran] [tree 2014d381136c] [world 3c28630d6b] (2026-11-08T02:26:31Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / OK [ran] [tree 2014d381136c] [world 3c28630d6b] (2026-11-08T02:26:58Z)
- `python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / FAILED (1 classes: test_guard.ScratchNames) (start tree + this task's tests) [ran] [tree 2014d381136c] [world 3c28630d6b] (2026-11-08T02:27:02Z)
- `python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / OK [ran] [tree 2014d381136c] [world 3c28630d6b] (2026-11-08T02:27:02Z)
- (audit adversary) `a served folder name now lifts the tokens rule: checked that secrets.*, credentials.*, .env, keys and ~/.config paths are judged before it (they still refuse in web/), and only a *tokens* name is affected` → no issues [tree 2014d381136c] (2026-11-08T02:27:13Z)
- (audit intent) `board-tokens.json writes pass, so T-3701's train check clears; repo-root tokens.json still refused (test)` → no issues [tree 2014d381136c] (2026-11-08T02:27:14Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / OK [ran] [tree 9e3542ca3b3c] [world 3c28630d6b] (2026-11-08T02:32:09Z)
- (audit adversary) `automated security review flagged the first version: a web folder name anywhere in the path exempted ~/.config/app/public/tokens.json; fixed in this commit (project root only, no dot folders, client/frontend dropped), tests for both escapes` → fixed [tree 9e3542ca3b3c] (2026-11-08T02:32:09Z)
- (audit intent) `board-tokens.json writes pass; repo-root, ~/.config and dot-folder tokens files are still refused (tests)` → no issues [tree 9e3542ca3b3c] (2026-11-08T02:32:09Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / OK [ran] [tree 9e3542ca3b3c] [world 3c28630d6b] (2026-11-08T02:32:10Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k design_tokens_are_not_credentials` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: ScratchNames 0s) / OK [ran] [tree 67c0298e6ed1] [world 3c28630d6b] (2026-11-08T04:08:04Z)
- `fm prove --infra` → ✗ exit 1 · pass     setup-plugins.sh [shellcheck] / infra: 4 passed, 1 failed, 0 unproven [ran] [tree 67c0298e6ed1] [world 3c28630d6b] (2026-11-08T04:08:04Z)
- (audit self) `re-read the landed merge cf502ccf8 (fmguard._is_credential and test_guard): intent met (plugin/web/live/board-tokens.json and static/css/tokens.json pass), edge cases (a dot folder, a path outside the project root, an empty or missing project_root, a bare tokens.json at the repo root, secrets/credentials names, which are judged earlier) all still refuse and are in the test list, operator message unchanged, maintainer: one 7-line block beside the existing design exemption with a T-3810 comment` → no issues [tree 281b9f00f686] (2026-11-08T04:25:36Z)
- (audit adversary) `read fmguard._is_credential: the exemption needs a path strictly inside ctx.project_root (_under on the unresolved path, relpath lowercase), no dot-named segment anywhere in the relative path, and a web|www|static|assets|public|css|scss|sass folder segment; it lifts only the *tokens* name rule, because secrets.*, credentials.*, .env, key files and the ~/.config checks run before it, and a stem of exactly 'token' stays refused; traversal like web/../.ssh/tokens.json is normalised by the guard before this point and ~/.config/app/public/tokens.json and repo/.cache/web/tokens.json are in the refuse list of the test. Residual: a project rooted at the home folder exempts ~/public/tokens.json, which is a served-folder name by design` → no issues [tree 281b9f00f686] (2026-11-08T04:25:36Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree cf88b310ccce] [world 3c28630d6b] (2026-11-08T08:04:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d686991bf)` → as recorded before the merge, after lane tip d686991bf [tree cf88b310ccce] (2026-11-08T08:04:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d686991bf)` → as recorded before the merge, after lane tip d686991bf [tree cf88b310ccce] (2026-11-08T08:04:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d686991bf)` → as recorded before the merge, after lane tip d686991bf [tree cf88b310ccce] (2026-11-08T08:04:47Z)
## Log
- 2026-11-08T02:25:45Z created
- 2026-11-08T02:26:08Z lane: ~/.claude/foreman.lanes/T-3810 on foreman/T-3810
- 2026-11-08T02:26:12Z planned: it has criteria and steps
- 2026-11-08T02:26:14Z focused
- 2026-11-08T02:26:14Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T02:51:33Z merged foreman/T-3810 in merge train
- 2026-11-08T02:52:54Z verified: the full suite is green on cf502ccf8, which contains cf502ccf8
- 2026-11-08T08:04:52Z done
- 2026-11-08T08:04:58Z lane removed: ~/.claude/foreman.lanes/T-3810
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3707 [FIX L, active, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-s…
- T-2904 [CLEAN M, dropped, 1 steps] Keep 12's port scripts (port.py, annotate.py) in the repo under site/tools, writing…
- T-2957 [FEATURE M, done, 3 steps] Re-sync site/ to the converged illustrated forge (critique 7 converged: landing round 7, tower round 4): the redrawn eight stations as …
- decision 2026-11-04: Recommendation: build Sampo's own model family generic across every Sampo project in this order — the training lake (T-2974), a retrieval baseline d…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The Ward no longer refuses a design-tokens file in a project's web asset folder (plugin/web/live/board-tokens.json, static/css/tokens.json) as a credential; tokens.json at a repo root, under a dot folder or anywhere in ~/.config still is one (T-3810)
TITLE: Ward: design tokens in a web asset folder are no credential (T-3810)
LESSON: A name rule needs the context that tells its two meanings apart: tokens beside a page's assets are colours, the same word in a config folder is a secret.
NUMBERS: none: no metric moves
DOCS: none: a guard rule's reach
## Measurements
none: no metric moves
## Lessons
- A name rule needs the context that tells its two meanings apart: tokens beside a page's assets are colours, the same word in a config folder is a secret.
## Plan gaps
- failed first: step 1 web asset folders count as design folders; tests both ways
