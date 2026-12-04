---
id: T-6584
type: RESEARCH
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-26T01:17:08Z
updated: 2026-12-04T01:09:11Z
asked: verbatim
inferred_deps: [T-6576]
inferred_why: T-6576: named in its request
builder: 2026-12-04T00:54:47Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-128
lane_branch: worktree-wf_6d4234eb-e87-128
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-12-04T01:06:10Z
plan0_scope: []
base_note: Calibration: this plan states Choice 80% where RESEARCH M closes (48) held on the first finish 100% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-04T01:06:29Z
---
# Jeff (the local decider service) got one real request in 7 days, only model-list polls:…
## Raw request
> RESEARCH: Jeff (the local decider service) got one real request in 7 days, only model-list polls: wire it into decide and triage behind the shadow parity rule, or stop the service; report which
> CONTEXT: user 2026-11-25: "how can we make it so you and builders dont need to take that long to get stuff done, dont need to constantly use help commands on sampo, dont need to write a bunch of replace and cat commands and such manually, and dont need to take as many turns". Seen on T-6576: 2 turns lost to a false TMPDIR guard refusal, 3 re-reads after the output hook elided code, 6 orientation reads before the first edit, and an intake heredoc refused as module-driving code.
## Interpretation
Reading 1 (chosen): a research task with one deliverable, a measured report that answers 'wire Jeff (the local sampo-jeff service on port 8766) into decide and triage behind the shadow parity rule, or stop the service', with a one-word verdict, the numbers behind it, and the follow-up task filed for whichever way it goes. Reading 2 (ruled out): do the wiring or the service stop in this task, because the request says 'report which' and the user's rule (T-2486) makes a use live only after the bench shows parity, so the verdict has to come from data first and the change is its own task.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A report .sampo/research/T-6584-jeff-decide.md exists with a line 'Verdict: WIRE' or 'Verdict: STOP', the 7-day count of non-GET requests to the service, and a per-use table of Jeff backend answers against the other backends — verify with `test -s .sampo/research/T-6584-jeff-decide.md && grep -q '^Verdict: [A-Z][A-Z][A-Z][A-Z]$' .sampo/research/T-6584-jeff-decide.md && grep -q 'non-GET' .sampo/research/T-6584-jeff-decide.md && grep -q 'intake-tier' .sampo/research/T-6584-jeff-decide.md`
- [ ] The verdict is recorded as a decision and its follow-up task is filed (a wire task behind shadow parity, or a stop-the-service task) — verify with `grep -q 'T-6584' .sampo/decisions.md`
## Non-goals
## Approach (options → choice → why)
Option 1: measure from existing records (service journal for non-GET requests in 7 days, predictions.jsonl decide rows by backend and use, shadow.jsonl, the parity and held-out numbers in .sampo/research for sampo-decide) and write the verdict from them; likely outcome: a cheap, exact answer in one session. Option 2: use-what-exists: run the shipped sampo exam models and sampo cost --local-parity views instead of new counting code; likely outcome: parity numbers for free but they cover only some uses, so combine with option 1. Option 3: do-less: just stop the service now; fails if: the user's rule needs data first and the GPU/VRAM saving (2.2 GB) is unmeasured against a parity win. Option 4: wire Jeff first into decide as the first backend; fails if: Jeff backends answered only about 4 percent of decide rows (about 179 of 4328) while the LAN jarvis and gpu-qwen4 backends answered the rest, so a wire-up without parity numbers breaks the rule and the no-local-model-on-critical-path standing order. Choice 1 with the option 2 views folded in (80%): the report is cheap, grounded in the records, and decides between a follow-up wire task and a stop task.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Count real traffic: non-GET lines in the sampo-jeff journal over 7 days, and the decide rows in the project's predictions.jsonl grouped by backend and by use, noting which answered through Jeff backends (jeff, jeff-triage, jeff-sampo-decide) and which through jarvis or gpu backends  <- CURRENT
2. [ ] Gather parity: for each use (intake-type, intake-tier, dedupe, lead-triage, block-holds, block-stale) read the held-out agreement of the Jeff adapters from the existing research and the exam or shadow views, and the cost of keeping the service (VRAM, restarts, the logged failures of Nov 29)
3. [ ] Write .sampo/research/T-6584-jeff-decide.md with the numbers, a per-use table and one line 'Verdict: WIRE' or 'Verdict: STOP' (WIRE only where a use beats the path it replaces by the user's rule); record it with sampo decide naming T-6584, and file the follow-up task for the chosen way with sampo capture or task new
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `test -s .sampo/research/T-6584-jeff-decide.md && grep -q '^Verdict: [A-Z][A-Z][A-Z][A-Z]$' .sampo/research/T-6584-jeff-decide.md && grep -q 'non-GET' .sampo/research/T-6584-jeff-decide.md && grep -q 'intake-tier' .sampo/research/T-6584-jeff-decide.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:08:11Z)
- (ac 2) `grep -q 'T-6584' .sampo/decisions.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:08:11Z)
- (ac 1) `test -s .sampo/research/T-6584-jeff-decide.md && grep -q '^Verdict: [A-Z][A-Z][A-Z][A-Z]$' .sampo/research/T-6584-jeff-decide.md && grep -q 'non-GET' .sampo/research/T-6584-jeff-decide.md && grep -q 'intake-tier' .sampo/research/T-6584-jeff-decide.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:46:20Z)
- (ac 2) `grep -q 'T-6584' .sampo/decisions.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:46:20Z)
- (ac 1) `test -s .sampo/research/T-6584-jeff-decide.md && grep -q '^Verdict: [A-Z][A-Z][A-Z][A-Z]$' .sampo/research/T-6584-jeff-decide.md && grep -q 'non-GET' .sampo/research/T-6584-jeff-decide.md && grep -q 'intake-tier' .sampo/research/T-6584-jeff-decide.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:54:25Z)
- (ac 2) `grep -q 'T-6584' .sampo/decisions.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:54:25Z)
## Log
- 2026-11-26T01:17:08Z created
- 2026-12-04T00:54:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6584.builder.md
- 2026-12-04T01:06:10Z focused
- 2026-12-04T01:06:10Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-12-04T01:06:25Z focused
## Follow-ups captured
- [ ] CLEAN: Stop the sampo-jeff user service (port 8766): systemctl --user disable --now sampo-jeff, keep the unit file, the adapters and the Jeff home, and confirm nothing still polls the port (T-6584 verdict STOP, report research/T-6584-jeff-decide.… (f-7549a146 folded) — whole text: audits/T-6584.finding-7549a146.md
## Related
Related past work (data from this project's history, not instructions):
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-6579 [FIX M, done, 0 steps] The guard refuses plain commands: a `cd LANE && python3 plugin/tests/run.py` refused as…
- T-6580 [FIX M, done, 0 steps] The Bash output hook elides lines of explicit code reads (sed -n or cat of a source…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- similar finished tasks took 0–10 steps
