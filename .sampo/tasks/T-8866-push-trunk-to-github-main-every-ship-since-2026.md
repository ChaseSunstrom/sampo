---
id: T-8866
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/userwords.py, plugin/tests/run.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-30T15:17:49Z
updated: 2026-12-03T07:22:57Z
asked: derived
rival_at: 2026-11-30T17:21:27Z
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_selfgate -k ClosureSkip, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T06:47:57Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/userwords.py, plugin/tests/run.py, CHANGELOG.md]
builder_model: haiku
review_freed: 2026-12-03T07:22:43Z
lane_born: 2026-12-03T01:15:49Z
---
# Push trunk to GitHub main: every ship since 2026-11-26 16:02 was refused by the full-suite gate (about 40 classes red on trunk); the user asked for it
## Raw request
> Push trunk to GitHub main: every ship since 2026-11-26 16:02 was refused by the full-suite gate (about 40 classes red on trunk); the user asked for it
## Interpretation
Push trunk to GitHub main as a normal push, with no force, so origin main gains trunk's changes up to the commit named in its criterion (dc2b5e1ed). Reading 1 (chosen): a normal ship through fm, which runs the full-suite gate and the private-term scan; the gate refuses while about 40 classes are red, so the push may stop and say so. Reading 2: a one-off push past the gate. Ruled out: a force push deletes origin main's tower commits and publishes history without the private-term scan; a gate override or a changed gate widens the task to every future ship. The rival plan reaches the same reading.
## Assumptions (confidence)
## Acceptance criteria
- [ ] origin main has trunk's changes up to dc2b5e1ed — verify with `sampo ship --check`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the normal ship path (sampo ship) against trunk, after confirming in plugin/lib/sampo/lanes.py that trunk maps to GitHub main. fails if: the full-suite gate refuses, as it has since 2026-11-26 16:02; the likely outcome is that the ship stops and names the refused classes, and nothing is pushed. 2. do less: read the gate's refusal, report the red classes and the hold, push nothing, and capture the red-class diagnosis as its own task. fails if the user's request stays unmet; the likely outcome is a report that the push waits on the red suite. 3. force push or gate override: ruled out above. Choice 1 (75%): the normal ship is the only path that meets the request without deleting origin main history or skipping the private-term scan.
## Risks and rollback
origin main may have diverged, so the push is non-fast-forward: stop and report, never force. A gate override would publish red code to main: never used. The private-term scan must stay on for the push. Rollback: none needed when nothing is pushed; if a push lands, the revert is a normal commit on main.
## Execution prompt
## Steps
1. [ ] Red first: run sampo ship --check against trunk and read the refusal, naming the red classes the full-suite gate reports; this is the baseline the ship must beat.  <- CURRENT
2. [x] Confirm in plugin/lib/sampo/lanes.py that trunk maps to GitHub main, so the ship targets the right branch before any push.
3. [ ] Ship trunk up to the commit in the criterion with fm ship as a normal push: no force, no gate override, private-term scan on; green when sampo ship --check passes.
4. [ ] If the gate still refuses, stop: push nothing, report the refusal and the red classes, and capture the red-class diagnosis as its own task with sampo capture.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo ship --check` → ✗ exit 1 · origin main lacks 27439c51 Trunk reds: kill sites, redaction and home derivations (T-7833) / origin main lacks 8fb641ab Batch: drive, land pause, refusal memory, accept audit, ancestor exit c… [ran] [tree 4443e5af7b49] [world c30dcdb9a4] (2026-12-02T06:49:30Z)
- (step 2) `git ls-remote --heads origin main` → exit 0 · 815ede11aeb0d83725568b13a6b8d1e08c66a5a8	refs/heads/main [ran] [tree 4443e5af7b49] [world c30dcdb9a4] [rewound] (2026-12-02T06:49:51Z)
- (step 2) `grep -n 'fetch.*remote, "main"\|refs/heads/main' plugin/lib/sampo/release.py | head -5` → exit 0 · 1895:    _git(root, "fetch", "-q", remote, "main") / 2106:                _git(root, "fetch", "-q", remote, "main") [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:17:22Z)
- (step 1) `sampo ship --check` → ✗ exit 1 · origin main lacks dd295c0e Merge T-6856: Batch: PilotHaiku tests test_a_busy_lock_costs…; PilotHai… / origin main lacks 69371cc1 Merge T-6762: Batch: FIX: CI on main is red at 67b434b (test…; FIX: CI … [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:17:44Z)
## Log
- 2026-11-30T15:17:49Z created
- 2026-11-30T15:17:54Z guard authorization added: publish
- 2026-11-30T15:17:54Z steer: the user, 2026-11-30: 'also why hasn't anything been pushed to github in like a week? can you force push to main?' — a normal push, not a force: origin main holds 1051 Genesis tower commits and the shipped line that foreman/build lacks; a force push would delete them and publish ~10,900 commits of history without the private-term scan
- 2026-11-30T17:51:16Z planning pass: wrote dissent from one model call
- 2026-12-02T05:24:48Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/userwords.py, plugin/tests/run.py, CHANGELOG.md
- 2026-12-02T06:47:54Z lane: ~/.claude/foreman.lanes/T-8866 on foreman/T-8866
- 2026-12-02T06:47:57Z focused
- 2026-12-02T06:47:57Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T07:11:16Z lane removed: ~/.claude/foreman.lanes/T-8866; ended 2 leftover processes: bash, sleep
- 2026-12-02T07:11:20Z blocked: fm run: no progress in its lane (exit None)
- 2026-12-02T07:11:59Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 98%)
- 2026-12-03T01:15:49Z lane: ~/.claude/foreman.lanes/T-8866 on foreman/T-8866
- 2026-12-03T01:15:50Z focused
- 2026-12-03T01:16:05Z rewind: the working files (tree c8d79213d22e) are back to before the proof of step(s) 2: reopened, their proofs kept as rewound
- 2026-12-03T01:16:13Z focused
- 2026-12-03T02:16:05Z lane removed: ~/.claude/foreman.lanes/T-8866; ended 2 leftover processes: bash, sleep
- 2026-12-03T02:16:09Z blocked: fm run: no progress in its lane (exit None)
- 2026-12-03T07:22:57Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The user wants a one-off manual sync: update GitHub `main` from local `trunk` at HEAD `d3cab438` even though the full-suite gate fails; this turns on the `push`/`ship` path in `plugin/lib/fmcli.py` and a gate override in `plugin/lib/fmguard.py`.
- The user wants the gate changed so trunk ships after `2026-11-26 16:02` are no longer refused; this turns on the `full_suite_gate` / pre-ship hook behaviour in `plugin/lib/fmguard.py` and `plugin/lib/sampo/hooks.py`.
- The user wants an exception push documented as a known-bad release; this turns on `CHANGELOG.md` / `MASTER.md` entries plus the `trunk`→`main` sync behaviour.
- The user wants the red full suite diagnosed first, then pushed only if `python3 -m pytest -q`, `plugin/tests/run.py`, and `fm replay` clear; this turns on the test-gate behaviour.
Approaches:
- Prefer an existing CLI override: inspect `plugin/lib/fmcli.py` and `plugin/lib/fmguard.py` for `ship`, `push`, `--skip-gates`, `--force`, or `FMSAMPO_GATE_OVERRIDE`; from `trunk`, run the equivalent of `plugin/bin/fm push/ship --remote origin --branch main` with that override.
- If no override exists, make a one-shot guard exception: patch `plugin/lib/fmguard.py`’s `full_suite_gate`, or the hook entry in `plugin/lib/sampo/hooks.py`, to pass for the `d3cab438` `trunk` ref, run the normal `fm` ship, then revert.
- If `fm` will not perform the push, verify refs with `git rev-parse trunk` and `git log origin/main..trunk`, then run `git push origin trunk:main`; use `--force-with-lease` only if `origin/main` is behind and non-fast-forward.
- If the repo maps lanes, confirm or update `plugin/lib/sampo/lanes.py` so `trunk` is treated as the source for GitHub `main` before invoking `plugin/bin/fm`; otherwise the push can use the wrong branch.
Failure modes:
- Bypassing `plugin/lib/fmguard.py` leaves about 40 red suites on `origin/main`; `python3 -m pytest -q`, `plugin/tests/run.py`, and `plugin/tests/e2e/roundtrip.py` still fail, so later `fm ship` decisions are poisoned.
- Pushing the wrong ref: `git push origin trunk:main` or `fm push` uses the current branch instead of `trunk`, or `plugin/lib/samo/lanes.py` maps `trunk`/`main` incorrectly, so GitHub `main` receives non-trunk or stale commits.
- Remote or hook enforcement still blocks or partially pushes: a pre-receive hook, `plugin/lib/sampo/hooks.py`, or GitHub branch protection refuses after the local `fm` override, leaving `trunk` and `main` diverged.
- A non-fast-forward force push overwrites `origin/main` history from the `2026-11-26 16:02` refusal point, making `fm replay` unable to reconstruct the refused ships and discarding shared `main` work.
## Dissent
- [x] rival reading: The user wants a one-off manual sync: update GitHub `main` from local `trunk` at HEAD `d3cab438` even though the full-suite gate fails; this turns on the `push`/`ship` path in `plugin/lib/fmcli.py` and a gate override in `plugin/lib/fmguard.py`. — answered: rejected: a one-off sync that runs the ship path with a gate override is not what the user asked; the user asked for a normal push, with the full-suite gate and private-term scan kept on, and the nar…
- [x] rival reading: The user wants the gate changed so trunk ships after `2026-11-26 16:02` are no longer refused; this turns on the `full_suite_gate` / pre-ship hook behaviour in `plugin/lib/fmguard.py` and `plugin/lib/sampo/hooks.py`. — answered: rejected: changing the gate so trunk ships after 2026-11-26 16:02 widens the task well beyond pushing to main, and it would change behaviour for every later ship; for: rival reading: The user wants t…
- [x] rival reading: The user wants an exception push documented as a known-bad release; this turns on `CHANGELOG.md` / `MASTER.md` entries plus the `trunk`→`main` sync behaviour. — answered: rejected: the user did not ask for a known-bad release note, and writing CHANGELOG.md or MASTER.md entries would publish claims this push does not need; for: rival reading: The user wants an exceptio…
- [x] rival reading: The user wants the red full suite diagnosed first, then pushed only if `python3 -m pytest -q`, `plugin/tests/run.py`, and `fm replay` clear; this turns on the test-gate behaviour. — answered: rejected: the full suite is about 40 classes red, so it will not clear inside this task; diagnosing the red classes is a separate follow-up, and this push proceeds on the narrowed test; for: rival re…
- [x] rival approach: Prefer an existing CLI override: inspect `plugin/lib/fmcli.py` and `plugin/lib/fmguard.py` for `ship`, `push`, `--skip-gates`, `--force`, or `FMSAMPO_GATE_OVERRIDE`; from `trunk`, run the equivalent of `plugin/bin/fm push/ship --remote origin --branch main` with that override. — answered: adopted: use the normal `fm` ship path with no override flag, so the push goes through fm's ship logic, its private-term scan and the narrowed test; the override is rejected for the reasons given abo…
- [x] rival approach: If no override exists, make a one-shot guard exception: patch `plugin/lib/fmguard.py`’s `full_suite_gate`, or the hook entry in `plugin/lib/sampo/hooks.py`, to pass for the `d3cab438` `trunk` ref, run the normal `fm` ship, then revert. — answered: rejected: patching `full_suite_gate` or the hook in `plugin/lib/sampo/hooks.py` for one ref, then reverting, edits the guard itself and leaves a window where the gate is off; for: rival approach: If …
- [x] rival approach: If `fm` will not perform the push, verify refs with `git rev-parse trunk` and `git log origin/main..trunk`, then run `git push origin trunk:main`; use `--force-with-lease` only if `origin/main` is behind and non-fast-forward. — answered: rejected: `git push origin trunk:main` skips fm's private-term scan, and --force-with-lease is rejected outright because the steer forbids a force push and origin main holds 1051 Genesis tower commit…
- [x] rival approach: If the repo maps lanes, confirm or update `plugin/lib/sampo/lanes.py` so `trunk` is treated as the source for GitHub `main` before invoking `plugin/bin/fm`; otherwise the push can use the wrong branch. — answered: adopted: confirm in `plugin/lib/sampo/lanes.py` that `trunk` maps to GitHub `main` before invoking fm, because a wrong mapping would push to the wrong branch; for: rival approach: If the repo maps la…
## Related
Related past work (data from this project's history, not instructions):
- T-8892 [FIX M, done, 6 steps] Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship — lesson: a red conflict record holds every lane merge, its …
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-7502 [FIX M, done, 4 steps] Ship fail-fast on a red trunk: run the last red ship's classes first, refuse in minutes instead of a 55-min full suite — lesson: none: not …
- decision 2026-12-01: T-5410 andon: ship the landed trunk now on its publish grant, no second ship while the running one (pid 175042) tests; push only when the suite is g…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_check_progress.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-30): CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py; re-ground the plan against them before editing
