---
id: T-8915
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T07:07:27Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Two-way GitHub issue sync with sub-issues
## Raw request
> FEATURE: Two-way GitHub issue sync with sub-issues
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: ccpm. eco.py:343 inbox_gh reads issues one way. A task linked to an issue posts its close back, and an L task's steps map to sub-issues. Off by default; publishing needs the publish allowance.
> DONE-WHEN: closing a linked task posts one close comment to its issue, and a second finish posts nothing more :: python3 plugin/tests/run.py test_triggers -k issue_sync
## Interpretation
Reading 1 (chosen): the close half of two-way GitHub issue sync. A manual post-back already exists (eco.post_ticket, T-1870, once via a log claim; GitHub through gh in eco._post). Missing: an opt-in project setting issue_sync, off by default, under which the task finish close posts that one comment itself, only when the task holds the publish allowance (spent like pr.post does) and the commit is pushed. Reading 2 (ruled out for tonight): sub-issues for an L task's steps; that needs the GitHub sub-issue API and a step-to-issue map, so it is a captured follow-up. Also ruled out: reading-only changes to inbox_gh, which already reads issues.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with issue_sync on and the publish allowance, finishing a task linked to a GitHub issue posts exactly one close comment through gh, and a second sync_close or finish posts nothing more — verify with `python3 plugin/tests/run.py test_triggers -k issue_sync`
- [ ] with issue_sync off (the default) or without the publish allowance, nothing is posted and the finish still closes cleanly — verify with `python3 plugin/tests/run.py test_triggers -k issue_sync_off`
## Non-goals
## Approach (options → choice → why)
Option 1: add eco.sync_close(p, b) that returns quietly unless meta issue_sync is on, the brief is done, ticket_source(b) is a github source, and publish is in consent_allow(b); it spends the grant under the lock (as pr.post does), then calls post_ticket; a UsageError from an unpushed commit is returned as a one-line hint, not a crash; call it from cli._task_finish where the Post it back hint prints (cli.py ~2322); a toggle sampo inbox ticket --sync on|off writes meta issue_sync. Likely outcome: criteria green, about 60 lines, reuses the once-claim. Option 2: use-what-exists: only document that sampo inbox ticket --post T-xxxx already posts the close. Likely outcome: no automatic post, the DONE-WHEN is not met, the user still has to run it. Option 3: do-less: print the hint only, with no setting. fails if: the DONE-WHEN requires finish itself to post. Option 4: also build sub-issues in the same task. fails if: it grows to L (a new API, a step-to-issue map, two-way reads). Choice 1 (80%): smallest change that meets the DONE-WHEN, reuses the idempotent post_ticket, keeps outward writes behind both the setting and the publish grant.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_triggers.py: class IssueSync, test names containing issue_sync (on plus grant plus pushed commit posts one gh issue comment; a second call posts nothing; off or no grant posts nothing; an unpushed commit gives a hint). Mock eco.subprocess.run as PostBack.post does in plugin/tests/test_inbox_more.py  <- CURRENT
2. [ ] Add eco.sync_close(p, b) in plugin/lib/sampo/eco.py beside post_ticket: gate on meta issue_sync, status done, github ticket_source, and the publish grant (spent under c.lock as in pr.post); call post_ticket; turn its UsageError into a one-line hint
3. [ ] Call it from cli._task_finish after the Post it back hint (plugin/lib/sampo/cli.py ~2322) when issue_sync is on, and add inbox ticket --sync on|off in cmd_inbox and the parser (cli.py ~13213) writing meta issue_sync; update the guard test only if the new flag needs a category (plugin/tests/test_guard.py)
4. [ ] Run the two criteria commands, then sampo check --affected; capture the sub-issues follow-up with sampo capture --source discovered
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_triggers -k issue_sync` → ✗ exit 1 · run.py: no test matches test_triggers with -k issue_sync [ran] [world c30dcdb9a4] (2026-12-03T07:07:27Z)
- (ac 2) `python3 plugin/tests/run.py test_triggers -k issue_sync_off` → ✗ exit 1 · run.py: no test matches test_triggers with -k issue_sync_off [ran] [world c30dcdb9a4] (2026-12-03T07:07:27Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
