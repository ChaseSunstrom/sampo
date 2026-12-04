---
id: T-6422
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T15:13:47Z
updated: 2026-11-26T01:49:55Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6639
---
# Treat logic errors and failures as a class to prevent, not just bugs to fix after the…
## Raw request
> How can we prevent logic errors/failures too, and I don't want to force local models where they're not needed, you can use local models to do some things, and to see if they're matching the performance of the frontier, but I want stuff done faster, and they take forever, etc. atleast on my hardware
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat logic errors and failures as a class to prevent, not just bugs to fix after the fact. For every piece of work, state the intended behavior and its invariants, preconditions, edge cases and failure modes before or while building, and check them.
- Prove behavior with tests that exercise the logic: boundary and empty inputs, error paths, state transitions, concurrency or ordering where relevant, and a regression test for every bug found. Run them, and report real output, including failures and skipped steps.
- Add machine-checkable guards where they fit: type checks, linters, static analysis, assertions on invariants, input validation, and property-based or fuzz tests for non-trivial logic. Wire them into the project's existing check or CI path rather than leaving them as one-off runs.
- Before calling work done, review the diff for logic flaws: off-by-one errors, wrong conditions, unhandled errors, race conditions, null or missing data, mismatched assumptions between callers and callees, and unintended effects on neighboring code. Fix what you find and re-run the checks.
- When a failure occurs, find the root cause, fix it at its source, and add a test or guard so the same class of failure can't recur silently. Don't patch symptoms or weaken tests to get green.
- For significant or risky logic, get an independent check: a separate review pass, a second model, or an executable cross-check against a reference implementation or known outputs. Don't rely on the author's own confidence.
- Choose models by task, not by default. Use the frontier model for work that needs it (planning, hard reasoning, tricky code, final review) and do not force local models onto work that doesn't call for them.
- Use local models only where they help: cheap, low-risk or bulk tasks, and as a benchmark to see whether they match frontier quality on this user's real tasks. Run those comparisons on a bounded sample with the same inputs and a concrete scoring criterion (tests pass, output matches, defect count).
- Put speed first. Don't route work to a local model if it is noticeably slower on this hardware. Time every local run, set a timeout or size limit, and fall back to the frontier model when a local run is slow or its quality is lower. Keep slow benchmark runs out of the critical path, in the backgrou…
- Record benchmark results (task type, local vs frontier quality, wall-clock time) in a short note in the repo or session. Use that record to decide which task types, if any, move to local models, and revisit it only when the hardware or models change.
- Act on these without asking, as part of normal work. Anything outward-facing, destructive or irreversible still needs the user's explicit go-ahead. That covers publishing, deleting or overwriting data, pushing, sending content to outside services, and spending beyond the budget.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T15:13:47Z created
- 2026-11-26T01:49:55Z batched into T-6639
## Follow-ups captured
