---
id: T-6742
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/agents.py, plugin/agents/fm-builder.md, plugin/lib/sampo/session.py, plugin/lib/sampo/spar.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:54Z
updated: 2026-12-02T16:30:24Z
asked: derived
batch: [T-4302, T-4520, T-4959, T-6240]
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_agents.py, python3 -I -m pytest -q plugin/tests/test_builder.py, python3 -I -m pytest -q plugin/tests/test_session.py]
rival_at: 2026-12-02T11:15:34Z
rival_split: true
---
# Batch: FIX: a builder launched (Agent, sampo:f…; FIX: in a session started in a folder b…; FIX: Ward reads arithmetic c…
## Raw request
> T-4302: FIX: a builder launched (Agent, sampo:fm-builder) for an existing lane is confined to whatever worktree the main session's working directory is in at launch, not to the lane its brief names: three fix-builders were refused every write ('Ward: blocked confine: outside this builder's worktree') because the session had cd'ed into another lane. Either sampo lane resume/recover is the one door and says so when an Agent is launched by hand for a lane, or the confine reads the lane from the builder's brief; and the launch line names the directory to be in.
> T-4520: FIX: in a session started in a folder before git init ran there, Claude Code's Agent tool refuses worktree isolation for the session's whole life ('not in a git repository'), so no builder lane can start and everything runs in the main thread (kith, 2026-11-12 19:12; the repo had existed for 90 minutes). Sampo notices the refusal (or a repo newer than the session) and says the one fix: restart the session with --continue at a safe point; sampo lane brief warns before the launch line
> T-4959: FIX: Ward reads arithmetic comparison as a redirect: 'echo $((a > b ? a : b))' is refused as an unbriefed write to file b (brief category; replay with scratchpad t4932_try.py and t4934_cmds.txt's last line); $((…)) text is no redirection
> T-6240: A pilot lens, fix session or builder that dies on the usage cap is recorded as capped, not as a verdict or a crash; at the reset a sweep retries every capped lane (pilot --retry, builder recover), with no hand chore
## Interpretation
Reading 1: do T-4302, T-4520, T-4959, T-6240 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6742. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4302: FIX: a builder launched (Agent, sampo:fm-builder) for an existing lane is confined to… works — verify with `python3 plugin/tests/run.py test_lanepilot -k T4302`
- [ ] T-4520: FIX: in a session started in a folder before git init ran there, Claude Code's Agent… works — verify with `python3 plugin/tests/run.py test_lanepilot -k T4520`
- [ ] T-4959: FIX: Ward reads arithmetic comparison as a redirect: 'echo $((a > b ? a : b))' is… works — verify with `python3 plugin/tests/run.py test_ward -k T4959`
- [ ] T-6240: a lens whose claude -p output says the usage limit was hit leaves the lane's stored outcome and tip unspent and writes outcome capped — verify with `python3 plugin/tests/run.py test_lanepilot -k Capped`
- [ ] T-6240: after budget reports the weekly window reset, the land/drive sweep re-runs each capped pilot and recovers each capped builder once — verify with `python3 plugin/tests/run.py test_lanepilot -k CapResetSweep`
## Non-goals
## Approach (options → choice → why)
1) use what exists: reuse the existing lane resolution in sampo lane resume for the builder brief, the existing git-repo check for the session refusal, and fix the Ward parser so $((…)) is skipped before redirect detection; likely outcome: each member's own test passes. 2) do less: fix only the T-4959 Ward parser and document the lane and git-init cases in the launch line; fails if: fix-builders are still refused writes for T-4302 and sessions still run in the main thread for T-4520. 3) rewrite Ward's shell parser; fails if: the broader change widens the blast radius of every Ward decision. Choice 1 (60%): the three fixes touch separate code paths, so reusing what exists keeps each change small and testable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4302: FIX: a builder launched (Agent, sampo:fm-builder) for an existing lane is confined to…  <- CURRENT
2. [ ] T-4520: FIX: in a session started in a folder before git init ran there, Claude Code's Agent…
3. [ ] T-4959: FIX: Ward reads arithmetic comparison as a redirect: 'echo $((a > b ? a : b))' is…
4. [ ] T-6240: test-first: stub a claude -p run returning the limit message, assert outcome capped and no changes_asked stamp
5. [ ] T-6240: reset sweep keyed on budget.rate_limits window change
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:54Z created
- 2026-11-27T14:08:46Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:08:53Z planning pass: scope plugin/lib/sampo/agents.py, plugin/agents/fm-builder.md, plugin/lib/sampo/session.py, plugin/lib/sampo/spar.py
- 2026-12-02T16:30:24Z planning pass: wrote dissent from one model call
## Follow-ups captured
- [ ] FIX: FIX: plugin/lib/sampo/agents.py rules_text() is a hardcoded literal and does not read plugin/rules/sampo.md; AGENTS.md and GEMINI.md exports never carry the standing work rules (f-8c72bd92 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Four independent FIX/feature tickets in the Sampo/Foreman plugin, each touching a different seam: T-4302 (Ward confine resolves the builder's worktree from the session cwd instead of the lane the brief names), T-4520 (Agent worktree isolation fails in a session that predates `git init`), T-4959 (Wa…
- T-4302 has two alternatives the ticket itself offers: (a) make `sampo lane resume/recover` the single door and warn when an Agent is launched by hand, or (b) make the confine read the lane from the builder's brief. Likeliest reading is both: (b) as the fix, plus the launch line naming the directory…
- T-4520 and T-6240 are partly detection/reporting rather than a fix: Sampo cannot repair the Claude Code session, only notice the refusal (or a repo newer than the session) and print "restart with --continue at a safe point", plus a warning in `sampo lane brief` before the launch line.
- Narrow reading: only the Ward-related tickets (T-4302, T-4959) are code bugs to fix now. T-4520 and T-6240 are messaging or new-feature work to be scoped separately.
Approaches:
- T-4959: in the Ward command parser (`plugin/lib/fmguard.py`), strip or tokenize `$((...))` arithmetic expansion before the redirect scan, so `>` inside it is not a write target. Replay with `t4932_try.py` and the last line of `t4934_cmds.txt`, then add that line as a regression case in `plugin/test…
- T-4302: have the confine check in `fmguard.py` / `hooks.py` resolve the lane from the builder brief (the lane id the brief names, mapped to its worktree via `lanes.py`), falling back to the session cwd only when the brief names no lane. Update the launch line in `sampo lane brief` to print the dire…
- T-4520: in `lanes.py`, when the Agent worktree launch returns "not in a git repository", or the repo's creation time is later than the session start, emit a single remedy message (restart with `--continue`). Add the same warning to `sampo lane brief` ahead of the launch line.
- T-6240: add a `capped` lane state in `lanes.py`, classified from the usage-cap signature in the builder, pilot-lens and fix-session exit paths. A sweep, keyed on the reset time, calls `pilot --retry` and `builder recover` for each capped lane.
Failure modes:
- T-4302: reading the lane from the brief lets a builder be confined to a lane other than the one the user intends, if the brief is stale or hand-edited. Brief parsing also needs a deliberate answer when the brief names no lane or two lanes, otherwise the confine fails open.
- T-4959: stripping `$((...))` naively breaks on nested parens, on `$(( ))` mixed with `$( )` command substitution, and on a real redirect that follows it (`echo $((1+1)) > f`). That would turn a false positive into a missed unbriefed write, which is worse.
- T-4520: the "repo newer than the session" heuristic misfires on a session that legitimately started in a repo and was re-initialised, or on clock and mtime skew. It would then show a restart warning that does not apply.
- T-6240: a usage-cap death is misclassified as `crash` or `verdict` when the cap message is matched by text. It also races the sweep: if the reset hasn't happened, the retry just dies capped again. Retrying a lane whose worktree was meanwhile changed by another session can also clobber that work.
## Dissent
- [x] rival reading: Four independent FIX/feature tickets in the Sampo/Foreman plugin, each touching a different seam: T-4302 (Ward confine resolves the builder's worktree from the session cwd instead of the lane the brief names), T-4520 (Agent worktree isolation fails in a session that predates `git init`), T-4959 (Wa… — answered: adopted: the four tickets are independent seams and are batched under one plan, review and commit, each with its own criterion.
- [x] rival reading: T-4302 has two alternatives the ticket itself offers: (a) make `sampo lane resume/recover` the single door and warn when an Agent is launched by hand, or (b) make the confine read the lane from the builder's brief. Likeliest reading is both: (b) as the fix, plus the launch line naming the directory… — answered: adopted: the Ward confine reads the lane the brief names (fix b), and the launch line names the directory. Option (a) is covered by the launch line warning.
- [x] rival reading: T-4520 and T-6240 are partly detection/reporting rather than a fix: Sampo cannot repair the Claude Code session, only notice the refusal (or a repo newer than the session) and print "restart with --continue at a safe point", plus a warning in `sampo lane brief` before the launch line. — answered: adopted: Sampo cannot repair the Claude Code session. It notices the refusal or a repo newer than the session, prints the remedy (restart with --continue at a safe point), and warns in sampo lane bri…
- [x] rival reading: Narrow reading: only the Ward-related tickets (T-4302, T-4959) are code bugs to fix now. T-4520 and T-6240 are messaging or new-feature work to be scoped separately. — answered: rejected: the batch brief names criteria for all four, so narrowing to the Ward tickets would leave two named members undone.
- [x] rival approach: T-4959: in the Ward command parser (`plugin/lib/fmguard.py`), strip or tokenize `$((...))` arithmetic expansion before the redirect scan, so `>` inside it is not a write target. Replay with `t4932_try.py` and the last line of `t4934_cmds.txt`, then add that line as a regression case in `plugin/test… — answered: adopted: strip or tokenize $((...)) before the redirect scan in fmguard.py, and add the t4932 line as a regression case.
- [x] rival approach: T-4302: have the confine check in `fmguard.py` / `hooks.py` resolve the lane from the builder brief (the lane id the brief names, mapped to its worktree via `lanes.py`), falling back to the session cwd only when the brief names no lane. Update the launch line in `sampo lane brief` to print the dire… — answered: adopted: the confine resolves the lane from the brief via lanes.py and falls back to the session cwd only when the brief names no lane.
- [x] rival approach: T-4520: in `lanes.py`, when the Agent worktree launch returns "not in a git repository", or the repo's creation time is later than the session start, emit a single remedy message (restart with `--continue`). Add the same warning to `sampo lane brief` ahead of the launch line. — answered: adopted: when the Agent worktree launch reports not in a git repository, or the repo is newer than the session, emit one remedy message in lanes.py and in sampo lane brief.
- [x] rival approach: T-6240: add a `capped` lane state in `lanes.py`, classified from the usage-cap signature in the builder, pilot-lens and fix-session exit paths. A sweep, keyed on the reset time, calls `pilot --retry` and `builder recover` for each capped lane. — answered: adopted: add a capped lane state classified from the usage-cap signature, and a reset sweep that calls pilot --retry and builder recover for each capped lane.
