---
id: T-3897
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T07:31:40Z
updated: 2026-11-08T21:31:58Z
base: b9fd56321c020770d4b43da7b03b7e0352921934
base_tree: 54305b6155c1cbe56fcb3b10aac91c8bf04c98b9
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T07:31:52Z
plan0_scope: []
verified: ok
unproven: [meaning, typed]
lane_stop: merged 2026-11-08T21:27:56Z
lane_verified: 73026434ac736cbb9e65290346b69eba6564665d
---
# sampo prove --infra checks a compose override file (docker-compose.gpu.yml beside docker-compose.yml) with its base, as compose runs it, instead of alone, where it fails 'has neither an image nor a build context' and holds every close (JARVIS T-0624 was blocked by it)
## Raw request
> sampo prove --infra checks a compose override file (docker-compose.gpu.yml beside docker-compose.yml) with its base, as compose runs it, instead of alone, where it fails 'has neither an image nor a build context' and holds every close (JARVIS T-0624 was blocked by it)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an override compose file beside its base passes when the pair is valid, and a broken override still fails — verify with `python3 plugin/tests/run.py -k test_a_compose_override_is_checked_with_its_base`
- [x] a staged change is refused for secret-like text only when its added lines hold it (T-3892) — verify with `python3 plugin/tests/run.py -k test_git_hygiene`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_infra
2. [x] pair the override with its base in infra.py; gates
## Resume here
## Docs impact
CHANGELOG.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_a_compose_override_is_checked_with_its_base` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: InfraProof 0s) / FAILED (1 classes: test_prove.InfraProof) [ran] [tree 2b334902a692] [world 3c28630d6b] (2026-11-08T07:32:23Z)
- (step 2) `python3 plugin/tests/run.py test_prove` → exit 0 · Ran 27 tests in 7.1s (9 jobs, 16 at a time; slowest: InfraFinish 2s, MigrationDialect 2s, ReleaseProofWithoutSetuptools 1s); 92 more green in the cache / OK [ran] [tree f3a53ddb349c] [world 3c28630d6b] (2026-11-08T07:39:46Z)
- (ac 1) `python3 plugin/tests/run.py -k test_a_compose_override_is_checked_with_its_base` → OK (2026-11-08T07:39:47Z)
- (step 1) `python3 plugin/tests/run.py -k test_a_compose_override_is_checked_with_its_base -k test_a_compose_file_that_needs_its_env_is_unproven_not_failed -k test_git_hygiene` → exit 0 · Ran 3 tests in 1.5s (2 jobs, 16 at a time; slowest: InfraProof 1s, Checks 0s) / OK [ran] [tree 7da3f6d18641] [world 3c28630d6b] (2026-11-08T07:53:26Z)
- (ac 2) `python3 plugin/tests/run.py -k test_git_hygiene` → OK (2026-11-08T07:53:27Z)
- `python3 plugin/tests/run.py -k test_a_compose_override_is_checked_with_its_base -k test_a_compose_file_that_needs_its_env_is_unproven_not_failed -k test_git_hygiene` → ✗ exit 1 · Ran 3 tests in 2.6s (2 jobs, 16 at a time; slowest: InfraProof 0s, Checks 0s) / FAILED (2 classes: test_prove.InfraProof, test_doctor.Checks) (start tree + this task's tests) [ran] [tree 7da3f6d18641] [world 3c28630d6b] (2026-11-08T07:53:52Z)
- `python3 plugin/tests/run.py -k test_a_compose_override_is_checked_with_its_base -k test_a_compose_file_that_needs_its_env_is_unproven_not_failed -k test_git_hygiene` → exit 0 · Ran 3 tests in 1.5s (2 jobs, 16 at a time; slowest: InfraProof 1s, Checks 0s) / OK [ran] [tree 7da3f6d18641] [world 3c28630d6b] (2026-11-08T07:53:52Z)
- (audit intent) `tests first: the override pair test and the unset-variable test failed before the change, pass after; the hygiene test failed on the old whole-file scan; ran the release check` → the JARVIS box's closes were refused by a valid compose override (gpu.yml) and by ${TAILSCALE_IP} unset in the scratch copy; both now pass or read unproven, and a broken override still fails [tree 7da3f6d18641] (2026-11-08T07:54:01Z)
- (audit edge) `tests first: the override pair test and the unset-variable test failed before the change, pass after; the hygiene test failed on the old whole-file scan; ran the release check` → an override without its base is checked alone as before; a base that is itself broken fails the pair; a new file with a secret is still refused (all its lines are added) [tree 7da3f6d18641] (2026-11-08T07:54:01Z)
- (audit adversary) `tests first: the override pair test and the unset-variable test failed before the change, pass after; the hygiene test failed on the old whole-file scan; ran the release check` → a secret appended to a file that already held one is still refused (the added line is scanned) [tree 7da3f6d18641] (2026-11-08T07:54:01Z)
- (audit self) `tests first: the override pair test and the unset-variable test failed before the change, pass after; the hygiene test failed on the old whole-file scan; ran the release check` → no findings [tree 7da3f6d18641] (2026-11-08T07:54:01Z)
## Log
- 2026-11-08T07:31:40Z created
- 2026-11-08T07:31:44Z set priority=urgent
- 2026-11-08T07:31:45Z lane: ~/.claude/foreman.lanes/T-3897 on foreman/T-3897
- 2026-11-08T07:31:52Z focused
- 2026-11-08T07:31:52Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T07:53:20Z scope: plugin/lib/sampo/doctor.py check_git_hygiene + test_doctor (T-3892): the release check's doctor refused this change for secret-like text that test_prove.py already held (GITHUB_TOKEN fixture, pwd= [REDACTED]; it now scans only the lines a staged change adds; blocks criterion 2's gate, so fixed inline
- 2026-11-08T07:54:03Z done
- 2026-11-08T20:14:40Z merged foreman/T-3897 in merge train
- 2026-11-08T21:27:56Z merged foreman/T-3897 in merge train
- 2026-11-08T21:28:01Z lane removed: ~/.claude/foreman.lanes/T-3897
- 2026-11-08T21:31:58Z verified: the full suite is green on ef69471fa, which contains 73026434a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3746 [FEATURE M, active, 5 steps] sampo bench swe: run SWE-bench Verified through Sampo's own agent (Smith / sampo code) with any model profile: a stratified subset (d…
- T-2334 [FIX M, done, 2 steps] A task always gets a start point: a git timeout at focus or at finish is retried, never read as no start commit — lesson: A timeout is not …
- T-2104 [FEATURE M, done, 5 steps] fm genesis drift/sweep — gen-0 MUST/NEVER drift check with a cold read, the §7 sweep in… — lesson: Never write a literal triple backtic…
- decision 2026-11-04: The gen-4 Mission brainstorms ran without their --deepen rounds: sampo ideas dropped them on its own because today's risk budget is spent (8 of 6: 6…
## Lessons
- a whole-file secret scan blocks every later edit of a file whose fixtures look secret; scan what the change adds
## Plan gaps
- failed first: step 1 failing test in test_infra
