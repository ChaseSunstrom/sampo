---
id: T-8411
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:44Z
updated: 2026-12-03T12:51:54Z
asked: derived
batch: [T-7293, T-7294, T-7295, T-7296, T-7332, T-7656, T-8131, T-8151]
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
---
# Batch: fm run --service on: two concurrent cal…; A run unit start waiting on a manual ru…; Run --service on rollback re…
## Raw request
> T-7293: FIX: fm run --service on: two concurrent calls with different flags both pass the exists check, and the last writer's flags land in the unit (serve.py:402-415); flock a per-project file around check, write and enable (found in T-7051 audit)
> T-7294: FIX: a run unit start waiting on a manual run's lock has no upper bound and reads as active the whole wait (serve.py:1945-1947) (found in T-7051 audit)
> T-7295: FIX: run --service on rollback removes the unit file but not an enable symlink, leaving a dangling wants link off cannot find (serve.py:419-423) (found in T-7051 audit)
> T-7296: FIX: run --service _run_flags re-parses sys.argv and returns [] silently with no verb: build the unit flags from the parsed args and refuse when the verb is missing (serve.py:380-396) (found in T-7051 audit)
> T-7332: run and serve unit text: foreman_home() reaches the '# foreman-home:' line without the control-character refusal FOREMAN_HOME gets, so a newline in HOME injects a unit directive (serve.py:343,355; also serve.py:66) (found in T-7051 audit)
> (a follow-up captured on T-7190)
> T-7656: lanepilot.py:747 (the local reviewer's brief) embeds audits/ files without labelling the paths in the brief text; use auditrun._embed marks + mark_embedded like run() does (T-7418 review)
> (a follow-up captured on T-6188)
> T-8131: FIX: T-5500 brief and core rules: the fix_for rules cover system only; extend to brief and core or split
> T-8151: FIX: the T-6149 reviewer brief is 12,938 chars against the 7,800 limit, so its review cannot run; trim or split the brief generator for batches
## Interpretation
Reading 1: do T-7293, T-7294, T-7295, T-7296, T-7332, T-7656, T-8131, T-8151 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8411. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7293: no fm run --service writer exists; run does not write a unit or a flock file for it — verify with `python3 plugin/tests/run.py test_serve`
- [ ] T-7294: the run-active probe in serve.py does not wait on run.lock and reports active only while the lock is held — verify with `python3 plugin/tests/run.py test_serve`
- [ ] T-7295: _remove_run_units removes a disabled run unit and its enable link on off — verify with `python3 plugin/tests/run.py test_serve`
- [ ] T-7296: no run unit flag builder re-parses sys.argv; the retired verb is absent from the CLI — verify with `python3 plugin/tests/run.py test_serve`
- [ ] T-7332: a newline in FOREMAN_HOME is refused by unit_text and no unit directive is injected — verify with `python3 plugin/tests/run.py test_serve`
- [ ] T-7656: the local reviewer brief labels each embedded audits/ file through auditrun marks — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-8131: the fix_for rules name brief and core as well as system scope — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] T-8151: the T-6149 reviewer brief fits BRIEF_MAX (7,800) after the spill, and a warning names what spilled — verify with `python3 plugin/tests/run.py test_cli`
## Non-goals
## Approach (options → choice → why)
Eight batch members, but five target fm run --service, which T-7051 retired: serve.py says nothing writes those units any more, and _run_flags is not in the tree. Only the live defects get fixes: the serve unit text (T-7332), the lane review brief embed (T-7656), the T-6149 brief size (T-8151) and the T-5500 fix_for scope (T-8131). The retired members are closed with a test that pins the retirement. 1. Fix the live members in place: serve.unit_text (serve.py ~72) refuses control characters in c.foreman_home() as it does for p.root, so a newline in FOREMAN_HOME cannot inject a unit directive (T-7332); lanepilot._brief_text (lanepilot.py 747) labels embedded audits/ files with auditrun._embed marks and mark_embedded as run() does (T-7656); cli.py BRIEF_MAX (9943) and the spill loop (10468-10711) get a split so the T-6149 reviewer brief fits 7,800 characters (T-8151); hooks.py fix_for (4966) covers brief and core rules as well as system (T-8131). For the retired members (T-7293, T-7295, T-7296, T-7294) a test in test_serve asserts that no run unit is written and that _remove_run_units still removes the disabled unit. fails if: the spill split in cli.py changes the brief text a reviewer already gets for small batches. 2. Reuse helpers: serve.py already has _env_word for control-character refusal and _path_env escaping, so unit_text reuses that style; lanepilot already calls auditrun, so the mark and mark_embedded calls are copied from run(); cli already spills growing parts to ID.context.md, so the size fix extends that spill. likely outcome: small diffs in five functions with no new module. fails if: auditrun._embed cannot be called from lanepilot without a project argument, which then needs the same argument threaded through. 3. Do less: fix only T-7332 (the injection, a security defect) and T-8151 (the review that cannot run), and close the other six as follow-ups or obsolete. likely outcome: a smaller change; T-7656 and T-8131 stay open for another round. Choice 2 (70%): fix the four live members in place with the existing helpers, close the four retired members with a pinning test, and one shared gate run at close. Option 3 is the fallback if the brief split needs a user decision on what a reviewer loses.
## Risks and rollback
Touches the serve unit text (every fm serve start writes it), the lane pilot review brief (every local reviewer call), the review brief generator (every audit prep and batch review), and the hooks fix_for path (run on every Bash guard block). Affected: fm serve, lane pilot review, audit prep, guard messages. The retired verb means T-7293, T-7294, T-7295 and T-7296 have no live code to edit; their criteria are satisfied by a test that asserts the retirement, not by a fix. Rollback: revert the merge commit; no state format change.
## Execution prompt
## Steps
1. [ ] Write one failing test per live member in test_serve (T-7332), test_lanepilot (T-7656), test_hooks (T-8131) and test_cli (T-8151); run each alone with -k and confirm red.  <- CURRENT
2. [ ] Write the retirement tests in test_serve for T-7293, T-7294, T-7295 and T-7296 and confirm they pass on the current tree (they pin the retirement, no fix).
3. [ ] Fix T-7332 in serve.unit_text with the control-character refusal used by _env_word, then rerun test_serve -k for that test.
4. [ ] Fix T-7656 in lanepilot._brief_text by calling auditrun._embed and mark_embedded as run() does.
5. [ ] Fix T-8151 in cli.py by spilling the next largest part when the brief is over BRIEF_MAX; then T-8131 in hooks.fix_for.
6. [ ] Close the retired members as obsolete with the retirement tests as evidence; record T-7294 and T-7295 notes as partly obsolete.
7. [ ] Run the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:44Z created
- 2026-12-01T03:26:49Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py']
- 2026-12-03T12:51:54Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
