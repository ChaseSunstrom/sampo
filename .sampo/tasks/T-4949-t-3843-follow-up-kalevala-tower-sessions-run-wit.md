---
id: T-4949
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-18T04:10:16Z
updated: 2026-12-03T08:28:29Z
---
# T-3843 follow-up: Kalevala tower sessions run with Bash open; allow only Bash(sampo…
## Raw request
> T-3843 follow-up: Kalevala tower sessions run with Bash open; allow only Bash(sampo genesis:*) and writes under TMPDIR
## Interpretation
Reading 1 (chosen): session_argv in plugin/lib/sampo/kalevala.py builds the headless tower session with Bash open (only Edit/Write tools are disallowed); make it run under --permission-mode dontAsk with --tools Bash,Read,Grep,Glob and --allowedTools Bash(sampo genesis:*) Read Grep Glob, so the only Bash a session can run is sampo genesis, and documents reach the tower through stdin (sampo genesis put NAME --file - with a heredoc) instead of a file under TMPDIR. Reading 2 (ruled out): also allow Write under $TMPDIR; the TMPDIR path is per-session and unknown when argv is built, and stdin to put removes the need for any write at all, which is stricter than the request.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a tower session's argv has --permission-mode dontAsk, --tools Bash,Read,Grep,Glob and an --allowedTools list holding Bash(sampo genesis:*) and no bare Bash, and the prompt tells it to file documents with sampo genesis --tower NAME put NAME --file - from a heredoc, not a TMPDIR file — verify with `python3 plugin/tests/run.py test_kalevala -k KalevalaStep`
- [ ] the child-launch registry text for kalevala.py::session_argv no longer says full tools and the claude gate and child-launch tests stay green — verify with `python3 plugin/tests/run.py test_child_launch test_claude_gate`
## Non-goals
## Approach (options → choice → why)
Option 1: dontAsk + explicit allow list + stdin heredoc to put; likely outcome: any other Bash command, Write or Edit is refused with no prompt; matches auditrun.py's argv precedent. Option 2: use-what-exists: keep the current argv and rely on the Ward hooks; likely outcome: Bash stays open, which is the follow-up's complaint. Option 3: do-less: only add --allowedTools without dontAsk; fails if the user's defaultMode is bypassPermissions or a broad allow rule, since then the allow list restricts nothing. Option 4: allow Write under TMPDIR via a path rule; fails if the session TMPDIR is not known when argv is built, and still leaves two write paths. Choice 1 (85%): strictest, smallest diff (session_argv and session_prompt), same flags auditrun already proves.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests in plugin/tests/test_kalevala.py (KalevalaStep): assert session_argv has --permission-mode dontAsk, --tools Bash,Read,Grep,Glob, --allowedTools with Bash(sampo genesis:*) and never a bare Bash; assert session_prompt names --file - and no longer says $TMPDIR (update the existing $TMPDIR assertion in test_a_session_prompt_does_one_step_and_its_cost_is_kalevalas)  <- CURRENT
2. [ ] In plugin/lib/sampo/kalevala.py change session_prompt (heredoc piped to sampo genesis --tower NAME put NAME --file -, no repo or state writes) and session_argv (add the three flags; keep --disallowedTools NO_EDIT and --max-budget-usd)
3. [ ] Update the kalevala.py::session_argv reason in plugin/tests/test_child_launch.py to say tools are limited to sampo genesis and read-only; run test_kalevala, test_child_launch, test_claude_gate; add a one-line CHANGELOG/MASTER note if the fmkalevala bullet names the tools
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T04:10:16Z created
## Follow-ups captured
