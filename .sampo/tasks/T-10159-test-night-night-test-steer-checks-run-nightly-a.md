---
id: T-10159
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T18:04:35Z
updated: 2026-12-03T18:47:02Z
asked: derived
---
# test_night.Night.test_steer_checks_run_nightly_and_the_report_names_the_rule_that_failed…
## Raw request
> test_night.Night.test_steer_checks_run_nightly_and_the_report_names_the_rule_that_failed is red on trunk: the steer checks report 'all hold' with no 'rule one' (fails on HEAD with no change in the batch)
## Interpretation
Reading 1 (chosen): test_night.Night.test_steer_checks_run_nightly_and_the_report_names_the_rule_that_failed is red on trunk: the nightly steer-checks job (sampo night --only 'steer checks', which runs `sampo genesis steer` in the fixture repo) reports 'steer checks: all hold' although the fixture has one user-steer rule whose check (python3 plugin/tests/run.py test_genesis) is a stub that exits 1, so the report should say 'rule one' and the job should exit non-zero and capture one 'The user's rule no longer holds' FIX. Find the cause (a product bug in core.steer_checks / verified_steers / the night subprocess, or a fixture gap since T-4845 made steers count only when they quote a genuine prompt) and fix it at the cause. Reading 2 (ruled out): loosen the assertion or drop the test, because the job's promise (a failing user rule is named in the night report and filed as a FIX) is real behaviour the user asked for (T-2350) and the test is the only guard of it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the nightly steer-checks job names a failing user rule and exits non-zero (the report tail contains 'rule one' and the job exit is not 0) — verify with `python3 plugin/tests/run.py test_night.Night.test_steer_checks_run_nightly_and_the_report_names_the_rule_that_failed`
- [ ] the rest of the night and steer suites stay green with the fix — verify with `python3 plugin/tests/run.py test_night test_steer test_prove_steer`
## Non-goals
## Approach (options → choice → why)
Option 1: reproduce by hand as the code does (create the fixture repo, record the steer with `sampo decide ... --cites ... --check`, run `sampo genesis steer --json` and read the raw lines/failed lists), then fix the one place the rule drops out; likely outcome: a small change in core.verified_steers (stamp or prompt-quote match in the night subprocess's environment) or in steer_checks, plus the test green. Option 2: use-what-exists: the sibling tests test_steer and test_prove_steer pass with the same helpers.user_steer, so diff what they set up against test_night (key shim on PYTHONPATH, FORKCLI_KEYFILE, FOREMAN_NO_PROMPT_MAC, project root) and copy only the missing setup into test_night; likely outcome: green fast if the gap is fixture-only, but it hides a real product defect if the nightly job in production also reports all hold. Option 3: do-less: only change the test's expectation to the 'all hold' text; fails if the product really drops the user's rule at night, since a failing rule would then never be reported or filed. Option 4: make `genesis steer` print the refused steers (verified_steers' second list) so an unverified rule is never silently 'all hold'; fails if the cause is elsewhere (the check never runs), and is a bigger change than the red test needs, so only add it if the cause is a refused steer. Choice 1 (70%): the test is red on trunk with no batch change, in 1 second, so the run reaches the job and the output is cheap to read raw; reading the real lines first shows which of the four causes it is before any edit.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce by hand, not by reading code: in a scratch repo record a user-steer decision with a check that exits 1 (as the test does), run `sampo genesis steer --json` and `sampo night --only 'steer checks' --json`, and read the raw lines, failed and captured lists; note whether the steer is counted (core.verified_steers good vs refused), settled, or its check never ran  <- CURRENT
2. [ ] Write or tighten the failing test first (test_night, test_steer): the failing check's rule is named in the report and the job exits non-zero; if the cause is a refused steer in the night subprocess, also pin that `genesis steer` says so instead of 'all hold'
3. [ ] Fix at the cause (core.steer_checks / verified_steers / night job env, or the fixture's key setup in helpers if it is only a test gap), keeping the allowlist in check_argv and the one-FIX-per-rule-per-commit capture
4. [ ] Run test_night, test_steer, test_prove_steer, test_standing_steers and the full gates (sampo check --affected, then the full check at close); record evidence and finish
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_night.Night.test_steer_checks_run_nightly_and_the_report_names_the_rule_that_failed` → ✗ exit 1 · Ran 1 tests in 14.3s (1 jobs, 16 at a time; slowest: Night 1s; cpu 11.7 s) / FAILED (1 classes: test_night.Night) [ran] [world c30dcdb9a4] (2026-12-03T18:47:02Z)
- (ac 2) `python3 plugin/tests/run.py test_night test_steer test_prove_steer` → ✗ exit 1 · Ran 135 tests in 60.4s (48 jobs, 16 at a time; slowest: Night 22s, NightGuards 3s, NightLong 2s; cpu 58.9 s); 76 more green in the cache / FAILED (1 classes: test_night.Night) [ran] [world c30dcdb9a4] (2026-12-03T18:47:02Z)
## Log
- 2026-12-02T18:04:35Z created
## Follow-ups captured
