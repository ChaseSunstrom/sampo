---
id: T-5988
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:16:52Z
updated: 2026-12-03T08:30:23Z
asked: derived
---
# Claude launch scan (LaunchSites) misses Popen calls with a variable argv; follow the…
## Raw request
> Claude launch scan (LaunchSites) misses Popen calls with a variable argv; follow the variable or require a named builder for every claude argv
## Interpretation
Reading 1 (chosen): the test scan launch_sites() in plugin/tests/test_child_launch.py only sees a claude argv written as a list literal (claude first, or behind env) or a claude_cmd() call, so a Popen/run whose argv is a variable built another way (cmd = ['nice', 'claude']; cmd = []; cmd.append('claude'); cmd = ['claude']; cmd += [...]; exe = 'claude'; cmd = [exe, '-p']) is missed; make the scan follow that variable inside its function and module. Reading 2 (ruled out): ban every Popen with a variable argv in plugin/lib/sampo (about 106 sites, most git/tmux) because it would force a named builder on every unrelated subprocess call and is a refactor, not a scan fix.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the scan finds a claude launch whose argv is a variable (append, +=, single-element list, exe variable, nice prefix) and skips claude --version and non-claude variables — verify with `python3 plugin/tests/run.py test_child_launch -k FollowsVariable`
- [ ] every launch site the extended scan finds in plugin/lib/sampo is routed or allowed with a reason and no listed site is stale — verify with `python3 plugin/tests/run.py test_child_launch -k LaunchSites`
## Non-goals
## Approach (options → choice → why)
Option 1: in launch_sites() add a second pass: for each call named Popen/_popen/run/check_output/check_call/call/exec*/spawn* whose first arg is a Name, resolve that name through its assignments (Assign, AugAssign, append/extend/insert) in the enclosing function then module top level, depth-limited, through lists, BinOp, Starred, IfExp, list()/which() calls, and record file::function as kind 'flow' when a claude word appears (skip when next element is --version/plugin/remote-control/--help); likely outcome: closes the gap, real tree yields no or a few new sites to route or allow with a reason. Option 2: use-what-exists: only widen the current list-literal rule (claude within the first 6 elements, single-element list); likely outcome: catches the nice-prefix shape but not append/+= or exe variables, the gap stays. Option 3: do-less: add a grep-style string check of 'claude' near Popen; fails if: it flags prose and misses variables, the task said follow the variable. Option 4: require a named builder: every Popen with variable argv must come from a listed builder function; fails if: about 106 call sites to triage, far past S size. Choice 1 (80%): smallest change in the test file that follows the variable as the task asks; stays a test-only scan so no runtime cost or behaviour change.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in LaunchSites add test_the_scan_follows_a_variable_argv_into_a_launch (FollowsVariable in its name) writing a scanned file via self._write with shapes: cmd=['claude']; cmd+=['-p']; Popen(cmd) / cmd=[]; cmd.append('claude'); run(cmd) / exe='claude'; cmd=[exe,'-p']; Popen(cmd) / cmd=['nice','-n','5','claude','-p']; Popen(cmd) / a variable of ['claude','--version'] and of ['git','status'] that must NOT be found; confirm red  <- CURRENT
2. [ ] Implement in launch_sites(): helper _assigned(scope, name) and _has_claude(value, scopes, seen) (lists, tuples, BinOp, Starred, IfExp, BoolOp, list()/which() call args, claude_cmd calls, Names by recursion with a seen set; module scope reads tree.body only so large files stay fast), and a pass over launch calls whose arg 0 is a Name, recording file::function as 'flow'; update the launch_sites docstring
3. [ ] Run the real tree: python3 plugin/tests/run.py test_child_launch -k LaunchSites; for each new site the scan reports either route it through ideas.run_child or add it to ALLOWED with a reason sentence (more than 5 words); time the scan (it ran ~40 s per test before; do not make it slower than about 2x)
4. [ ] Run python3 plugin/tests/run.py test_child_launch for the whole module and sampo check --affected; finish with an audit note on what the flow pass does not follow (argv passed as a parameter is checked at its caller's literal)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_child_launch -k FollowsVariable` → ✗ exit 1 · run.py: no test matches test_child_launch with -k FollowsVariable [ran] [world c30dcdb9a4] (2026-12-03T08:30:23Z)
## Log
- 2026-11-22T21:16:52Z created
## Follow-ups captured
