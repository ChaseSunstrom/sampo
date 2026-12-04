---
id: T-8907
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:25:09Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Merge requests on GitLab and Bitbucket
## Raw request
> FEATURE: Merge requests on GitLab and Bitbucket
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: lake.py:27 parses four forge hosts, but PR operations call gh only. Add glab for GitLab and the Bitbucket API, chosen by the remote's host.
> DONE-WHEN: a GitLab remote opens a merge request through glab and a GitHub remote still uses gh :: python3 plugin/tests/run.py test_ship -k forge_glab
## Interpretation
Reading 1 (chosen): a new plugin/lib/sampo/forge.py picks the forge from the remote's host (github.com gh, gitlab hosts glab, bitbucket.org the REST API) and `sampo pr ID --open` opens the PR or MR for branch foreman/ID through it, behind the publish grant like `pr --post`; GitHub keeps gh. Reading 2 (ruled out): also swapping gh in pr threads, pr train and ci-watch for glab, because the task asks only to open requests and the DONE-WHEN names one test; those stay gh and are captured as follow-ups.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a GitLab remote opens a merge request through glab (title and redacted body passed, publish grant spent once) and a GitHub remote still uses gh pr create — verify with `python3 plugin/tests/run.py test_ship -k forge_glab`
- [ ] a Bitbucket remote opens a pull request through the Bitbucket REST API with a token from the environment and an unknown host refuses naming the supported forges — verify with `python3 plugin/tests/run.py test_ship -k forge_bitbucket`
## Non-goals
## Approach (options → choice → why)
Option 1: forge.py with host detection from `git remote get-url`, open_request(p, branch, base, title, body) building gh pr create, glab mr create, or a Bitbucket urllib POST, wired as pr --open in pr.py/cost.py/cli.py; likely outcome: green, about 100 lines, one new test file section. Option 2: use-what-exists: reuse ci._gh and pr.post by adding a glab branch inside _gh; likely outcome: _gh is shared by reads and merges whose gh-only JSON output the other forges do not match, so it mixes concerns and breaks pr train. Option 3: do-less: glab only, skip Bitbucket; fails if: the title promises Bitbucket and the criteria would not cover it. Option 4: a generic --forge flag with no host detection; fails if: the request says chosen by the remote's host. Choice 1 (80%): smallest change that keeps gh behaviour intact and each forge's argv testable with fake binaries. The sink-inventory test (test_outward_sink_inventory) walks glab argv and urllib Requests, so body text must pass redact_local before the call, as pr.post does.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_ship.py (class Ship): test_forge_glab_* sets origin URL to https://gitlab.com/o/r.git, puts fake gh and glab scripts on PATH that log argv, runs `sampo pr TID --open` with the grant and asserts glab mr create was called and gh not; a github.com URL asserts gh pr create; test_forge_bitbucket_* stubs urlopen via a fake local server or mock and asserts the POST route, bearer token and refusal for an unknown host; confirm red  <- CURRENT
2. [ ] Add plugin/lib/sampo/forge.py: kind(url) parses the host (ssh and https forms; self-hosted gitlab by a gitlab. prefix), open_request(p, branch, base, title, body) runs gh pr create, glab mr create --source-branch --target-branch --title --description, or POSTs to the Bitbucket 2.0 pullrequests route with the BITBUCKET_TOKEN env value; body goes through c.redact_local and c.redact first
3. [ ] Wire pr --open: pr.py open_pr(p, b, number-free) spends the publish grant like post() and calls forge.open_request with the brief's rendered description; cost.cmd_pr dispatches the --open flag and cli.py adds the argument; run the two new tests, then test_outward_sink_inventory and test_state_write_inventory and add reviewed entries only if the walk flags forge.py
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ship -k forge_glab` → ✗ exit 1 · run.py: no test matches test_ship with -k forge_glab [ran] [world c30dcdb9a4] (2026-12-03T06:25:09Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k forge_bitbucket` → ✗ exit 1 · run.py: no test matches test_ship with -k forge_bitbucket [ran] [world c30dcdb9a4] (2026-12-03T06:25:09Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
