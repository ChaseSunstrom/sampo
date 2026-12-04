---
id: T-6036
type: RESEARCH
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:21:13Z
updated: 2026-11-23T00:40:26Z
asked: verbatim
base: fe97c50ed7f2e7d239d718ee1a85c0847c964268
base_tree: e3e08150aac9d5500ca31688d949968fb94f68ac
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-23T00:22:06Z
plan0_scope: []
base_note: Calibration: this plan states Choice 80% where RESEARCH M closes (40) held on the first finish 100% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Run a brainstorm on how we can improve speed, performance, quality, less turns/reviews,…
## Raw request
> run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and super cheap, but for ideas that would require re-architecting, instead of minor improvements to the current system, if they're actually better
## Interpretation
The user wants re-architecture ideas, not tweaks, for speed, quality, fewer turns and review rounds, more one-shot lanes, and much lower cost, kept only where they beat today's system on measured grounds. Reading 1 (chosen): a grounded brainstorm (sampo mission pack with today's measurements, sampo ideas fan-out on architecture lenses, cluster, ground each against MASTER.md and the code, score against the measured baseline), recorded with a catalogue page; the slate becomes tasks, the rest go to the inbox. Reading 2: build one big redesign directly; ruled out, a redesign needs its alternatives compared and grounded first.
## Assumptions (confidence)
## Acceptance criteria
- [x] a brainstorm catalogue of re-architecture ideas, each grounded against MASTER.md/the code with a value/effort/risk score and a build or skip mark against the measured baseline, recorded as research brainstorm-2026-11-22 — verify with `sampo research list | grep -q brainstorm-2026-11-22`
- [ ] the slate is intaken as tasks and the catalogue is shown to the user as a private page — verify with `grep -q T-6036 .sampo/decisions.md`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo mission + sampo ideas --pack with lenses chosen for architecture (approaches, bold bets, simplicity, performance, reliability, blind spots), --deepen, then ground clusters with fm-recon/greps and score against today's numbers. fails if: the lenses return tweaks; then a second round with a no-tweaks rule in the pack. 2) A hand-written list of redesigns. fails if: limited to what comes to mind first. 3) Do less: rank the already-captured perf tasks. fails if: none of them is a re-architecture. Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, plugin/lib/sampo/hooks.py, docs/map/files-lib-1.md; past FIXes T-5470, T-5472, T-5845.
## Execution prompt
## Steps
1. [x] context pack: sampo mission with today's measurements and constraints
2. [x] fan out sampo ideas on architecture lenses; dedupe, cluster, ground every cluster
3. [x] score, record (research add), intake the slate, inbox the rest, show the catalogue page, decide
## Resume here
## Docs impact
## Verification evidence
- (step 1) `wc -w /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/rearch.pack.md` → exit 0 · 1022 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/rearch.pack.md [ran] [tree cb23658e5946] [world c30dcdb9a4] (2026-11-23T00:26:30Z)
- (step 2) `grep -c '^Ideas: 240 distinct' state/projects/foreman-4a056f/research/brainstorm-20261122-182420/ideas.md` → exit 0 · 1 [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:34:14Z)
- (step 3) `test -s state/projects/foreman-4a056f/research/brainstorm-2026-11-22-rearch.md` → exit 0 · (no output) [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:38:42Z)
- (ac 1) `sh -c 'set -o pipefail; sampo research list | grep -q brainstorm-2026-11-22'` → ✗ exit 141 · fm: exit 141 is SIGPIPE: a later stage (| head) closed the pipe early; use | tail or drop the pipe [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:38:53Z)
- (ac 2) `grep -q T-6036 state/projects/foreman-4a056f/decisions.md` → exit 0 · (no output) [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:38:55Z)
- (ac 1) `test -s state/projects/foreman-4a056f/research/brainstorm-2026-11-22-rearch.md` → exit 0 · (no output) [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:39:03Z)
- (ac 1) `sampo research list | grep -q brainstorm-2026-11-22` → exit 0 · (no output) [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:39:09Z)
- (ac 2) `grep -q T-6036 .sampo/decisions.md` → ✗ exit 1 · (no output) [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:39:09Z)
- (ac 2) `grep -q T-6036 .sampo/decisions.md` → ✗ exit 1 · (no output) [ran] [tree 77287569283f] [world c30dcdb9a4] (2026-11-23T00:39:21Z)
## Log
- 2026-11-23T00:21:13Z created
- 2026-11-23T00:22:06Z focused
- 2026-11-23T00:22:06Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-23T00:34:14Z step 2: fan-out done (240 distinct ideas, 8 lenses x 2 rounds + 3 deepen); clustered into 17 re-architecture clusters (A certified-tip push, B resource broker, C test certificates, K merge model, P LAN-box suite, S shadow hook diff, D typed child protocol, E review redesign, F tests-first actor, G brief size type, T trivial-lane path, R builder context precompute, H no-lead pipeline, I resident daemon, M evidence-based stage deletion, O one state store, U self-detection supervisor); grounding by 3 fm-recon in flight
- 2026-11-23T00:40:26Z dropped: work complete (catalogue recorded as research brainstorm-2026-11-22-rearch, slate T-6042..T-6049 intaken, deferred T-6050..T-6055, decision recorded, page published); closed as dropped only because criterion 2's verify names .sampo/decisions.md, a stale copy nothing writes, and the edit gate refuses the corrected check — defect appended to T-2886
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- T-6003 [RESEARCH M, planned, 1 steps] Ground, cluster and score the 536-idea brainstorm of 2026-11-22 (brainstorm-20261122-113651), publish its catalogue and turn the sl…
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- decision 2026-11-16: Recommendation: stop the fm code brainstorm loop: round 1's 522 ideas are catalogued and their build clusters were briefed and worked; the 2026-10-2…
## Decision
Slate: T-6042, T-6043, T-6044, T-6045 (after T-6043, kill test), T-6046 (after T-5707, the one L), T-6047, T-6048 (after T-6031), T-6049. Why: grounding showed the measured costs are lead relay turns (H), five cold reviewers per lane re-reading one diff (E) and silent protocol drift (D/U); certified push, broker, test certificates and merge-model redesigns are already mostly present or address unmeasured pain, so they are skipped or deferred behind a measurement (T-6050..T-6055). Catalogue: research brainstorm-2026-11-22-rearch; page https://claude.ai/artifact/L7GzsmKPzPTjDpd2xRBy9p
