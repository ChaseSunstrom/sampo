---
id: T-5980
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-5938]
source: discovered
created: 2026-11-22T20:53:35Z
updated: 2026-11-22T22:30:00Z
asked: derived
builder_model: sonnet
base: ddad024ccb17e5ad04cdeed69e4dd0e0133c29ac
base_tree: 0018d016ea4584a851a47058785257f07993044c
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T21:26:13Z
plan0_scope: []
builder_returned: 2026-11-22T21:54:34Z
pilot_for: 2026-11-22T21:54:34Z
review_tree: 595341749e98
pilot_done_for: 2026-11-22T21:54:34Z
reviewed_tip: 0ebb022d9d9836bbc19fa79644673db758e37771
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py
accepted_at: 1795384740.2
lane_stop: merged 2026-11-22T22:09:46Z
verified: strong
---
# The guard parses a confined 'sampo ship' with Sampo's own argparse parser and fails closed on any expansion; a killed ship gives its grant back only after ls-remote shows main lacks its head
## Raw request
> The guard parses a confined 'sampo ship' with Sampo's own argparse parser and fails closed on any expansion; a killed ship gives its grant back only after ls-remote shows main lacks its head
## Interpretation
Automated security review of T-5938's a32484c14: (1) HIGH fmguard _ship_auto_on re-implements argparse: prefix expansion, '--' and option-value pairing differ from argparse, so a word the guard reads as an option value can reach argparse as the positional 'auto on'; (2) HIGH an unquoted filled --task value ($X) may split into several words ('T-1 auto on') and is allowed; (3) MEDIUM train._term_grant gives a spent grant back when the ship's output lacks the shipped line, without asking the remote, so a push that landed but wasn't printed is double-spendable. Reading 1 (chosen): fix the class: the guard never re-implements a parser — it runs the ship subparser from cli._build_parser (parse_known_args on the shlex words, exit suppressed) and fails closed (blocks) on any word with an unquoted expansion ($, backticks, globs) or any parse error; the give-back asks the remote (ls-remote, as release._push_landed does) and keeps the grant spent when the remote has the head or can't be reached. Reading 2: patch each parser case; ruled out, a hand parser always differs somewhere.
## Assumptions (confidence)
## Acceptance criteria
- [x] a confined 'sampo ship -- auto on', 'sampo ship --t $X', 'sampo ship --task $X' (unquoted) and every prefix/value trick in a table test are blocked, a killed ship whose remote already has its head keeps the grant spent, and an unreachable remote keeps it spent — verify with `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: import the real ship subparser into the guard (its startup cost measured; cached per process) and the tokenizer's quoting info; _term_grant reuses release._push_landed. fails if: importing cli in the guard's hot path is too slow (then a frozen spec of the ship options generated from argparse at build time, tested to match). 2) Fail closed on every confined 'sampo ship' with any option. fails if: a worker's legitimate 'sampo ship --check' is blocked (acceptable: confined workers never ship). 3) Do less: block 'sampo ship' entirely for confined workers. fails if: none known; kept as the fallback if 1 is slow. Choice 3 if confined workers never need ship (check the callers), else 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: the table of parser tricks; check whether confined workers ever need sampo ship; then the guard change and the give-back check
## Resume here
<!-- auto -->
- 2026-11-22T21:34:33Z step 1/1: test-first: the table of parser tricks; check whether confined workers ever need sampo ship; then the guard change and the give-back check
- git: worktree-agent-a621604736aa5d990; 6 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_land_ship.py
- touched since last checkpoint: plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, .fm-scratch/walk2.py, plugin/tests/test_guard.py, plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_land_ship.py
## Docs impact
none: no doc names the hand walk or the give-back rule (test_docs green)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → ✗ exit 1 · Ran 17 tests in 5.4s (2 jobs, 16 at a time; slowest: TermGrant 3s, ShipAutoParser 0s; cpu 4.0 s) / FAILED (1 classes: test_guard.ShipAutoParser) [ran] [tree b0e251ce3d79] [world c30dcdb9a4] (2026-11-22T21:51:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → exit 0 · Ran 18 tests in 6.1s (2 jobs, 16 at a time; slowest: TermGrant 4s, ShipAutoParser 0s; cpu 4.0 s) / OK [ran] [tree 595341749e98] [world c30dcdb9a4] (2026-11-22T21:52:19Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → exit 0 · Ran 18 tests in 6.1s (2 jobs, 16 at a time; slowest: TermGrant 4s, ShipAutoParser 0s; cpu 4.0 s) / OK [ran] [tree 595341749e98] [world c30dcdb9a4] (2026-11-22T21:52:19Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → exit 0 · Ran 18 tests in 4.9s (2 jobs, 16 at a time; slowest: TermGrant 3s, ShipAutoParser 0s; cpu 3.9 s) / OK [ran] [tree 595341749e98] [world c30dcdb9a4] (2026-11-22T21:52:52Z)
- `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → ✗ exit 1 · Ran 18 tests in 16.1s (2 jobs, 16 at a time; slowest: TermGrant 5s, ShipAutoParser 0s; cpu 8.2 s) / FAILED (2 classes: test_land_ship.TermGrant, test_guard.ShipAutoParser) (start tree + this task's tests) [ran] [tree 595341749e98] [world c30dcdb9a4] (2026-11-22T21:53:17Z)
- `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → exit 0 · Ran 18 tests in 5.2s (2 jobs, 16 at a time; slowest: TermGrant 3s, ShipAutoParser 0s; cpu 3.9 s) / OK [ran] [tree 595341749e98] [world c30dcdb9a4] (2026-11-22T21:53:17Z)
- (audit intent) `fm-reviewer (sonnet), round 1, read of 0ebb022d9` → met: confined sampo ship read by the real ship parser, ~55 tricks blocked, parity test from cli._build_parser; killed-ship grant waits for ls-remote [tree 595341749e98] (2026-11-22T21:58:57Z)
- (audit adversary) `fm-reviewer (sonnet), round 1, read of 0ebb022d9` → ok: 2 LOW (renamed symlink, late ref update after SIGKILL) folded into T-6002; cmd_ship_auto's lane refusal backstops [tree 595341749e98] (2026-11-22T21:58:57Z)
- (audit edge) `fm-reviewer (sonnet), round 1, read of 0ebb022d9` → ok: import failure fails closed; hardcoded origin noted (T-6002) [tree 595341749e98] (2026-11-22T21:58:58Z)
- (audit operator) `fm-reviewer (sonnet), round 1, read of 0ebb022d9` → ok: one ls-remote (15 s cap) per ship start and per killed ship; parser built once per process [tree 595341749e98] (2026-11-22T21:58:58Z)
- (audit maintainer) `fm-reviewer (sonnet), round 1, read of 0ebb022d9` → LOW: timeout matched by message text; typed exception in T-6002 [tree 595341749e98] (2026-11-22T21:58:59Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_land_ship -k ShipAuto -k TermGrant` → exit 0 · Ran 18 tests in 6.3s (2 jobs, 16 at a time; slowest: TermGrant 5s, ShipAutoParser 0s; cpu 4.1 s) / OK [ran] [tree c760d954188c] [world c30dcdb9a4] (2026-11-22T22:11:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0ebb022d9)` → as recorded before the merge, after lane tip 0ebb022d9 [tree c760d954188c] (2026-11-22T22:11:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0ebb022d9)` → as recorded before the merge, after lane tip 0ebb022d9 [tree c760d954188c] (2026-11-22T22:11:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0ebb022d9)` → as recorded before the merge, after lane tip 0ebb022d9 [tree c760d954188c] (2026-11-22T22:11:39Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0ebb022d9)` → as recorded before the merge, after lane tip 0ebb022d9 [tree c760d954188c] (2026-11-22T22:11:39Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0ebb022d9)` → as recorded before the merge, after lane tip 0ebb022d9 [tree c760d954188c] (2026-11-22T22:11:39Z)
## Log
- 2026-11-22T20:53:35Z created
- 2026-11-22T20:53:49Z set priority=urgent
- 2026-11-22T21:26:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5980.builder.md
- 2026-11-22T21:26:13Z focused
- 2026-11-22T21:26:13Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T21:54:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T21:55:54Z lane pilot: pilot could not run: exit 1: sampo: T-5980: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T22:09:46Z merged worktree-agent-a621604736aa5d990 in merge train
- 2026-11-22T22:11:48Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:11:53Z done
- 2026-11-22T22:11:53Z land: close commit pending
- 2026-11-22T22:29:59Z committed 47fb48b97 (1 file)
- 2026-11-22T22:30:00Z land: close committed
- 2026-11-22T22:30:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a621604736aa5d990
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5938 [FEATURE S, done, 1 steps] Keep main pushed: after each post-merge verify passes in full, the land ships trunk to the remote's main itself (no hand sampo ship) — …
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- playbook Shell script errors (bash -n, ShellCheck, bats) (fm playbooks show build/shell-build)
- decision 2026-10-30: [revisited: feel free to push to main] [cites: user steer 2026-10-29: push to main without asking] [check: python3 plugin/tests/run.py test_ship.Shi…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: A builder's or lane pilot's sampo ship is read by Sampo's own ship parser and blocked on any shell expansion or parse error, and a killed ship's spent grant is given back only after ls-remote shows main lacks its head (T-5980).
TITLE: Guard reads a confined sampo ship with Sampo's own parser; killed-ship grant waits for the remote (T-5980)
LESSON: Never re-parse a verb's argv by hand in a guard: use the verb's own parser and block what it cannot read; and a give-back after a child's death must ask the remote, since the child's silence is not proof its push did not land.
NUMBERS: none: a guard and give-back rule change, no metric
DOCS: none: no doc names the hand walk or the give-back rule (test_docs green)
WHY-NOT-CAUGHT: no test fed the guard prefix, double-dash or quoted-variable spellings of auto on, and no test killed a ship whose push landed before its print.
LENSES: cost: one sampo.cli import per guard process (first call under 2 s, later calls under 0.05 s, asserted) and one ls-remote of at most 15 s per killed ship x ~100 agents; error: fails closed (parse error, import failure, unknown remote all block or leave the grant spent); races: a push landing between the before and after ls-remote leaves the grant spent; test: test_land_ship.TermGrant.test_term_grant_a_remote_that_has_the_head_keeps_the_grant_spent and test_guard.ShipAutoParser (red on the start tree); input: argv words from the builder are never run, only parsed, and `$`, backtick, glob, brace and `<(` words are refused.
## Measurements
none: a guard and give-back rule change, no metric
## Why not caught
no test fed the guard prefix, double-dash or quoted-variable spellings of auto on, and no test killed a ship whose push landed before its print.
## Lessons
- Never re-parse a verb's argv by hand in a guard: use the verb's own parser and block what it cannot read; and a give-back after a child's death must ask the remote, since the child's silence is not proof its push did not land.
## Files touched
- .fm-scratch/walk.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- .fm-scratch/walk2.py
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard_exec_vectors.py
- plugin/tests/test_land_ship.py
