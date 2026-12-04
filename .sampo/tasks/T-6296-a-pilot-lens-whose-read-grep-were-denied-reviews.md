---
id: T-6296
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T07:03:45Z
updated: 2026-11-28T02:43:39Z
asked: derived
inferred_deps: [T-5960]
inferred_why: T-5960: named in its request
done_in: T-6836
---
# A pilot lens whose Read/Grep were denied reviews nothing yet counts as changes needed (T-5960's edge lens, 2026-11-23: 'Read and Grep were both denied (don't ask mode)'): find why the dontAsk reviewer was refused (a path outside --add-dir: the context file or the main checkout), give it what it must read, and count a lens that read nothing as a failed run (retry, then escalate), never a verdict
## Raw request
> A pilot lens whose Read/Grep were denied reviews nothing yet counts as changes needed (T-5960's edge lens, 2026-11-23: 'Read and Grep were both denied (don't ask mode)'): find why the dontAsk reviewer was refused (a path outside --add-dir: the context file or the main checkout), give it what it must read, and count a lens that read nothing as a failed run (retry, then escalate), never a verdict
## Interpretation
A pilot lens runs claude -p with --permission-mode dontAsk, --tools Read,Grep,Glob, an empty cwd and --add-dir <lane> (auditrun._argv, ~166). A Read of any path outside the cwd and the added dirs is refused without a prompt, so a lens told to read a file elsewhere (the main checkout, a context file) reads nothing and still answers 'changes needed' (T-5960's edge lens, 2026-11-23: 'Read and Grep were both denied'). Reading 1 (chosen): find which path was refused by running _argv by hand once, add exactly the dirs the prompt names, and treat a reply that read nothing because tools were denied as a failed run (retry once, then escalate), never a verdict. Reading 2: switch lenses to bypassPermissions. Ruled out: it widens a reviewer to every path, the reason dontAsk was chosen (T-6005).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a stubbed lens reply that says its tools were denied is a failed run, not changes needed — verify with `python3 plugin/tests/run.py test_lanepilot -k DeniedLens`
- [ ] the reviewer argv lets the lens read the context file and the lane it is given — verify with `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven`
## Non-goals
## Approach (options → choice → why)
1) Reproduce by hand (all-runs-fail rule): run _argv on a tiny lane with the real prompt shape and read the raw output for the denied path; then --add-dir that path when the prompt names it (read-only Read,Grep,Glob, credential deny rules unchanged), and parse the reply: a denied-tools reply or zero successful tool results is a failed run that retries, then escalates. Likely outcome: no lens verdict is ever made from an unread lane. 2) Do less: only treat a denied reply as failed. Fails if: the lens keeps being refused on every retry, so every lane escalates to Sonnet. 3) Put the context in the prompt and never name a file. Fails if: a large lane's diff exceeds the prompt budget (whole-lane reads are why --add-dir exists). 4) Use what exists: auditrun._argv and deny_rules, the stream-json tool_result records the lens already returns, lanepilot's escalation path (lens_models, T-6164), the T-5960 transcript as the real sample. Likely outcome: one argv change and one parse check. Choice: 1 built on 4 (80%). Risks and rollback: an added dir widens what a reviewer can read (guard: only the lane and the one context file, and the credential deny rules still win); rollback: drop the extra --add-dir, the denied-run check stays.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] reproduce: run auditrun._argv's flags once by hand on a tiny lane and read the raw output for the refused path (all-runs-fail rule)  <- CURRENT
2. [ ] test-first: DeniedLens and ReadsWhatItIsGiven red on trunk
3. [ ] argv adds the paths the prompt names (lane, context file) under the same deny rules; a denied or read-nothing reply is a failed run that retries then escalates; docs/map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T07:03:45Z created
- 2026-11-26T01:51:44Z batched into T-6836
- 2026-11-28T02:43:39Z done in T-6836 (batch)
## Follow-ups captured
