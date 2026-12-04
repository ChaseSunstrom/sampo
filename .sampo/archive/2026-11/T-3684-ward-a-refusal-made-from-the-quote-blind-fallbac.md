---
id: T-3684
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T18:02:33Z
updated: 2026-11-08T06:56:20Z
base: 151f5383fc27b42b06329f42ac8b05fc53c1a677
base_tree: 15a84d3fb9c9bfbcc27d369b674d93e35aee3151
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T18:03:37Z
plan0_scope: []
builder_returned: 2026-11-07T18:07:41Z
lane_stop: merged 2026-11-07T19:29:48Z
lane_verified: 2399435d0946f30cfb785b64bb9e3af23bf6cfbb
group: Ward quote-blind parsing of interpreter code
verified: strong
unproven: [meaning]
---
# Ward: a refusal made from the quote-blind fallback split (shlex couldn't parse the line:…
## Raw request
> Ward: a refusal made from the quote-blind fallback split (shlex couldn't parse the line: node -e "…" with \" escapes and $(sed …) inside) names a command that is really text in a string ('at 1:23' in a JS string read as the at scheduler; a yeerr session, 2026-11-07) and offers a system grant; when the deciding words came from the fallback split, say so and name the fix (put the program in a heredoc or a file), instead of asking for a grant
## Interpretation
A refusal whose deciding words came from the quote-blind fallback split says so and leads with the mechanical fix (heredoc or file), not a grant. Decisions unchanged.
## Assumptions (confidence)
## Acceptance criteria
- [x] fallback-split refusal names heredoc fix before grant; plain at has no hint — verify with `python3 plugin/tests/run.py test_guard_debris`
## Non-goals
## Approach (options → choice → why)
Options: (a) thread a flag out of _tokens_read (lru_cache hides it); (b) in check(), for a Bash system block, re-test whether shlex parses the line and mark the Block; (c) reword every system block. Choose (b): minimal, no decision change.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first, then Block flag + message
## Resume here
## Docs impact
none: the diff touches only plugin/lib/fmguard.py and plugin/tests/test_guard_debris.py.
## Verification evidence
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard_debris.py` → ✗ exit 1 · Ran 4 tests in 1.110s / FAILED (failures=1) [ran] [tree 084390fb5d99] [world 2f1906870a] (2026-11-07T18:04:21Z)
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard_debris.py` → exit 0 · Ran 4 tests in 0.352s / OK [ran] [tree f82f1f6e18fa] [world 2f1906870a] (2026-11-07T18:06:54Z)
- (audit self) `Read the merged diff (2399435d0^1..2399435d0: plugin/lib/fmguard.py, plugin/tests/test_guard_debris.py): Block gets a fallback flag set in check() only for a Bash system block when _check_system fired while _shlex_fails(cmd) is true; message() puts the heredoc/file fix before the original refusal text, so it precedes any --allow grant; the decision (found/Block category) is untouched. Both tests (the node -e line with \" and $(sed) leads with heredoc before --allow; a plain at has no hint) match the criterion and the evidence run is 4 tests OK. Edge: a real system command on a line where shlex fails elsewhere also gets the hint (the original refusal is still quoted in it): follow-up captured.` → no issues; follow-up T-3826: the fallback hint also fires for a real system command refused on a line where shlex fails elsewhere [tree 281b9f00f686] (2026-11-08T04:22:42Z)
- (audit adversary) `The change touches the guard (plugin/lib/fmguard.py) but only the refusal text and a flag on Block: no allow/deny path reads Block.fallback, _FELL_BACK is cleared at the start of each Bash findings() call, and the hint tells the user to use a heredoc or file, which the guard still checks like any other command, so it cannot turn a refusal into a pass or suggest a grant bypass.` → no issues [tree 281b9f00f686] (2026-11-08T04:22:42Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_debris` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ); 4 more green in the cache / OK [ran] [tree f583037b752f] [world 3c28630d6b] (2026-11-08T06:53:17Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree f583037b752f] [world 3c28630d6b] (2026-11-08T06:53:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6198cd489)` → as recorded before the merge, after lane tip 6198cd489 [tree f583037b752f] (2026-11-08T06:53:17Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6198cd489)` → as recorded before the merge, after lane tip 6198cd489 [tree f583037b752f] (2026-11-08T06:53:17Z)
## Log
- 2026-11-07T18:02:33Z created
- 2026-11-07T18:03:34Z set approved=True
- 2026-11-07T18:03:35Z planned: it has criteria and steps
- 2026-11-07T18:03:37Z focused
- 2026-11-07T18:03:37Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T18:35:38Z criterion 1 verify: `nice -n 19 python3 -m unittest plugin.tests.test_guard_debris` → `python3 plugin/tests/run.py test_guard_debris`
- 2026-11-07T19:29:48Z merged worktree-agent-a8ea3ccd7a6a153b5 in merge train
- 2026-11-07T19:36:13Z verified: the full suite is green on 1d69bffb5, which contains 2399435d0
- 2026-11-08T06:56:10Z done
- 2026-11-08T06:56:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8ea3ccd7a6a153b5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3673 [FIX S, active, 2 steps] Ward: when curl … | python3 -c CODE is refused only because other commands on the line write (mkdir, docker run), the refusal says to run…
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-1561 [SECURITY S, done, 2 steps] Guard gap (pre-existing, found in T-1480): when shlex fails on nested quotes, _tokens' fal — lesson: A comment scanner that tracks one…
- decision 2026-10-21: T-1298: refusals for programs the guard couldn't read drop the --allow system route instead of keeping it
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: When Ward refuses a command because it could not parse the quoting (for example text like "at 1:23" inside a node -e string), the message now says so and tells you to use a heredoc or a file before it offers any grant. (T-3684)
TITLE: Ward: a refusal from the quote-blind split says so and names the heredoc fix (T-3684)
LESSON: When a guard decision can come from a degraded parse, record that on the verdict and say it in the message instead of presenting it as a clean finding.
NUMBERS: none: a message change, not a performance change; evidence is test_guard_debris, 4 tests OK.
DOCS: none: the diff touches only plugin/lib/fmguard.py and plugin/tests/test_guard_debris.py.
## Measurements
none: a message change, not a performance change; evidence is test_guard_debris, 4 tests OK.
## Lessons
- When a guard decision can come from a degraded parse, record that on the verdict and say it in the message instead of presenting it as a clean finding.
## Plan gaps
- failed first: step 1 tests first, then Block flag + message
## Files touched
- plugin/tests/test_guard_debris.py
- plugin/lib/fmguard.py
