---
id: T-3822
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T04:06:37Z
updated: 2026-11-08T20:48:39Z
base: 765a22b77b22af18a892211fd3de9d0406e32331
base_tree: 071ce7ade6d7c67455589e1ccf1849a17065d3fa
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-08T04:07:54Z
plan0_scope: []
lane_stop: merged 2026-11-08T05:08:31Z
lane_verified: f888d2298af4e19f91958a76bc277e59912e5777
verified: strong
unproven: [data]
---
# install.sh passes shellcheck again (SC2155 at line 78 fails fm prove --infra, so every task whose criterion runs it is left for a hand close)
## Raw request
> install.sh passes shellcheck again (SC2155 at line 78 fails fm prove --infra, so every task whose criterion runs it is left for a hand close)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fm prove --infra has no fail row — verify with `sampo prove --infra`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] split the PATH export at install.sh:78 into an assignment and an export
## Resume here
## Docs impact
none: an install script fix, no behaviour a doc describes
## Verification evidence
- (step 1) `sampo prove --infra` → exit 0 · infra: 10 passed, 0 failed, 2 unproven / Does not prove: that it deploys: each file passed its own validator offline, on a copy, never against a live system. [ran] [tree 11c54ee0733c] [world 3c28630d6b] (2026-11-08T04:08:17Z)
- `sampo prove --infra` → ✗ exit 1 · infra: 9 passed, 1 failed, 2 unproven / Does not prove: that it deploys: each file passed its own validator offline, on a copy, never against a live system. (start tree + this task's tests) [ran] [tree 11c54ee0733c] [world 3c28630d6b] (2026-11-08T04:08:42Z)
- `sampo prove --infra` → exit 0 · infra: 10 passed, 0 failed, 2 unproven / Does not prove: that it deploys: each file passed its own validator offline, on a copy, never against a live system. [ran] [tree 11c54ee0733c] [world 3c28630d6b] (2026-11-08T04:08:42Z)
- (audit self) `2-line diff; a uv that can't name its folder now stops with a message instead of exporting an empty PATH entry; die is defined at line 48; no other shell file fails shellcheck` → no issues [tree 11c54ee0733c] (2026-11-08T04:09:02Z)
- (audit adversary) `Read git diff M^1 M (install.sh)` → clean: uvbin=$(uv python dir --bin) is captured, checked with die on failure, then exported quoted as $uvbin:$PATH; no untrusted input reaches eval/exec, and it removes a swallowed-failure PATH of ':' (empty entry = cwd on PATH) risk [tree 2e10ced241f2] (2026-11-08T15:37:59Z)
- (audit self) `read git diff f888d2298^1 f888d2298 (install.sh lines 75-79): assignment split from export (SC2155), die defined earlier in the script, failure path stops with a message instead of exporting an empty PATH entry` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:29Z)
- (audit adversary) `tried an empty/failed uv output and a path with spaces or colons against install.sh:78-79: failure goes to die (nonzero exit), value is quoted in both uses and no eval/exec of it; no new fetch or shell=True; held` → clean: no exploitable path [tree 5c36e2e359fd] (2026-11-08T17:55:30Z)
- (ac 1) `sampo prove --infra` → exit 0 · infra: 10 passed, 0 failed, 2 unproven / Does not prove: that it deploys: each file passed its own validator offline, on a copy, never against a live system. [ran] [tree 99be9424d629] [world 3c28630d6b] (2026-11-08T20:48:25Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 99be9424d629] [world 3c28630d6b] (2026-11-08T20:48:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6fab89acd)` → as recorded before the merge, after lane tip 6fab89acd [tree 99be9424d629] (2026-11-08T20:48:25Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6fab89acd)` → as recorded before the merge, after lane tip 6fab89acd [tree 99be9424d629] (2026-11-08T20:48:25Z)
## Log
- 2026-11-08T04:06:37Z created
- 2026-11-08T04:07:48Z lane: ~/.claude/foreman.lanes/T-3822 on foreman/T-3822
- 2026-11-08T04:07:54Z focused
- 2026-11-08T04:07:54Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-08T04:09:03Z builder: returned (main session, lane commit 6fab89acd)
- 2026-11-08T05:08:31Z merged foreman/T-3822 in merge train
- 2026-11-08T05:09:49Z verified: the full suite is green on 1c74379ca, which contains f888d2298
- 2026-11-08T17:55:30Z close-prep: fresh self + adversary audits on current tree
- 2026-11-08T20:48:31Z done
- 2026-11-08T20:48:39Z lane removed: ~/.claude/foreman.lanes/T-3822
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2385-review: Verdict: changes needed.** I found no network or live-account path in the validator table, but there are six real defects. I only read the code a…
- T-2385 [FEATURE M, done, 4 steps] Infra proof (Mission 7, #6/#10): fm prove --infra runs the ecosystem's own validators on a task's infra files in a throwaway copy, offl…
- T-2461 [CLEAN L, done, 5 steps] Lean: fold six verbs into the verbs that already hold their job (proof → prove --rollup, triggers → outcomes --triggers, calibration → ou…
- decision 2026-10-31: Mission 7 (proof, #6 #10) approach A: grow fm prove into the one proof verb with a kind per domain (--docs, --infra, --migration, --data, --release;…
## Close fields
CHANGELOG: install.sh passes shellcheck again, so fm prove --infra stops failing (a newly installed shellcheck flagged SC2155 at the uv Python step), and a uv that can't name its Python folder stops the install with a message (T-3822)
TITLE: install.sh passes shellcheck again (T-3822)
LESSON: An infra check that skips a missing validator turns red the day the validator is installed; run it with the validator before relying on a green.
DOCS: none: an install script fix, no behaviour a doc describes
## Lessons
- An infra check that skips a missing validator turns red the day the validator is installed; run it with the validator before relying on a green.
## Files touched
- install.sh
- plugin/cards/py-none-guard/card.json
- plugin/lib/sampo/smith.py
- plugin/tests/test_cost.py
- plugin/tests/test_guard_exec_vectors.py
- plugin/tests/test_smith_cards.py
- research/callcards/slice.md
- research/callcards/t3181-pilot.jsonl
