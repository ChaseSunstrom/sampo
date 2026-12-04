---
id: T-8902
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:21:36Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# A PR comment can start a review or a fix
## Raw request
> FEATURE: A PR comment can start a review or a fix
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Claude Code GitHub Action (@claude), CodeRabbit, Codex cloud. No comment trigger in lib or hooks. Read new PR comments on the repo's open PRs during the poll that already reads checks (pr.py:130); a comment naming review or fix starts sampo:review or a fixer lane. @plugin/lib/sampo/triggers.py
> DONE-WHEN: a PR comment asking for review files a review task once, and a repeat of the same comment does not :: python3 plugin/tests/run.py test_triggers -k pr_comment
## Interpretation
Reading 1 (chosen): a verb `sampo pr comments` reads the comments of the repo's open PRs through gh (the same _gh call the train uses), and a comment from a trusted author (OWNER, MEMBER or COLLABORATOR) that opens with '@sampo review' or '@sampo fix' files one capture (review -> RESEARCH type 'review PR #N with sampo:review', fix -> FIX 'fix what PR #N comment asks'), keyed on the comment id so a repeat files nothing. The comment text is quoted as untrusted data. Reading 2 (ruled out): a daemon or webhook that reacts live and auto-starts a lane; the webhook is T-8903, and starting a lane is outward and needs the user's grant. Also ruled out: reading threads (pr.threads already turns review threads into steps) because those are code-review comments, not requests.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a trusted PR comment starting '@sampo review' files one RESEARCH capture naming the PR, and the same comment seen again files no second task; an untrusted author or a comment without the mention files nothing — verify with `python3 plugin/tests/run.py test_triggers -k pr_comment`
- [ ] '@sampo fix' files a FIX capture whose raw request quotes the comment body as untrusted data (defanged, redacted, fitted) — verify with `python3 plugin/tests/run.py test_triggers -k pr_comment_fix`
## Non-goals
## Approach (options → choice → why)
Option 1: new function pr.comment_requests(p, prs) in plugin/lib/sampo/pr.py (pure on gh's parsed JSON: number, comments[id, body, authorAssociation, url]) that calls eco.capture_once(source='pr-comment', key='CONTEXT: PR comment <id>, '), plus a `comments` subverb in cmd_pr that lists open PRs via _gh and feeds it; likely outcome: small, testable without gh, dedupes through the existing raw-request key. Option 2: use-what-exists: reuse pr.threads to add steps to a task; likely outcome: wrong, it needs a task id and only reads unresolved review threads, not a request to start work. Option 3: do-less: only parse the comment and print the request, no filing; fails if: the criterion needs a task filed once. Option 4: file through triggers.fold as a followup; fails if: a user-asked review would be held by the daily allowance and a comment request is not a discovered finding. Choice 1 (75%): capture_once with a stable key is the repo's own once-only mechanism, and the pure function keeps the test off gh.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: add class PrCommentTrigger to plugin/tests/test_triggers.py with tests named test_pr_comment_review_files_once, test_pr_comment_untrusted_or_unmentioned_files_nothing and test_pr_comment_fix_quotes_body_as_data, calling pr.comment_requests(p, prs) with hand-made gh JSON; run them red.  <- CURRENT
2. [ ] Add comment_requests(p, prs) to plugin/lib/sampo/pr.py: for each PR comment with authorAssociation in OWNER/MEMBER/COLLABORATOR and a body matching ^\s*@sampo\s+(review|fix)\b, build the text with c.fit(c.defang(c.redact(c.plain(body)))), call eco.capture_once(p, text, type, 'pr-comment', key=f'CONTEXT: PR comment {id}, ') and return the new task ids.
3. [ ] Wire `sampo pr comments` in cmd_pr in plugin/lib/sampo/cost.py (the ('threads','train') tuple) and the help/id text in cli.py: list open PRs with `gh pr list --json number,comments`, call comment_requests, print the ids filed; add 'pr-comment' to the trigger notes if the table needs a row; run test_triggers, test_pr_train and sampo check --affected.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_triggers -k pr_comment` → ✗ exit 1 · run.py: no test matches test_triggers with -k pr_comment [ran] [world c30dcdb9a4] (2026-12-03T06:21:36Z)
- (ac 2) `python3 plugin/tests/run.py test_triggers -k pr_comment_fix` → ✗ exit 1 · run.py: no test matches test_triggers with -k pr_comment_fix [ran] [world c30dcdb9a4] (2026-12-03T06:21:36Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
