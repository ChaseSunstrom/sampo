**Verdict: changes needed.** Two MEDIUM findings and one MEDIUM maintainer finding. AC2 is met. AC1 and AC3 are only partly confirmed and the tests were not run. All destructive sinks clear.

## lens: intent
- MEDIUM — plugin/lib/sampo/lanes.py:5823-5824 — `route()` sends a split child haiku in both modes, but the logged decision says haiku-first only in the default mode. The `model_route` docstring at lanes.py:5741 says the opposite again ("not haiku-first in that mode"). — Pick one behaviour, then align the code, the docstring and the decision. — confidence high — siblings: serve.py:8349 comment matches the code, not the decision.

## lens: adversary
- MEDIUM — plugin/lib/sampo/lanes.py:5875 with 5884-5896 and split_plan 5940-5943 — an absolute path in a step is dropped silently by the regex lookbehind. split_plan only declines `..`, so the docstring's "split_plan declines" is false. Repro: step 1 "Edit ~/repo/plugin/lib/sampo/x.py and plugin/a.py", step 2 "Edit plugin/lib/sampo/x.py and plugin/c.py". Both children get files, nothing overlaps, and both write x.py. — Decline any step with an absolute path token in split_plan, and correct the docstring. — confidence plausible (read from code, not run) — siblings: none found (grepped `_PLAN_FILE_RE`, `_plan_names`, `step_files`).
- Destructive sinks cleared:
  - lanepilot.py:2185 removes only `p.dir/SPOOL`, a constant name, and swallows FileNotFoundError.
  - pilotsig.py:289, 309, 312 and serve.py:1923, 1927, 2843 go through core.py:2304 `kill_group`, which calls killsafe.py:83-96. That refuses any pid that is not a real Popen child above 1, then falls back to `proc.kill()`. A Mock pid is a no-op.
  - serve.py:2233 unlinks `p.dir/HANDOFF_NAME` and swallows OSError.

## lens: maintainer
- MEDIUM — plugin/lib/sampo/split.py:85-87 — `add_child` ignores `_drop`'s False return. If the part's save fails and the drop also fails, the planned half-made part stays on disk as a standalone planned task. It is never appended to `kids` (split.py:117), so `split_unwind_failed` (split.py:125-128) never names it, which breaks the logged decision. Repro: make `save_brief` raise on the second save of a part. — Have `add_child` record a failed drop in a list the caller passes in, and report it in make_children. — confidence high — siblings: split.py:125.

## Acceptance criteria
- AC1 (LBrief): partly met. Default mode gives sonnet for a whole L (lanes.py:5743-5744) and haiku for children (lanes.py:5823). Route mode is unverified. test_lanes -k LBrief not run.
- AC2 (LUnplanned): met. lanes.py:7940 says "plan it first", and lanes.py:6638 covers --ready. No "stays in the main thread" wording remains in lanes.py.
- AC3 (LSplit): not met as written. split_plan (lanes.py:5925-5964) handles overlap and scope, but the absolute-path hole breaks "exactly those files". test_lanes -k LSplit not run.
- AC4 (test_docs): the grep finds no "stays in the main thread" in plugin/rules, agents, skills, docs, README or MASTER.md. The budget check is not verifiable without running test_docs.

## Implicit decisions
- A scope-less L lets split parts name any file (lanes.py:5962).
- A decline prints a stderr note and briefs the L whole (lanes.py:6001).
- builder_brief failures in the child loop are caught by a fixed exception list (lanes.py:6037); anything else escapes after the children exist.

## Not checked
Tests not run. Route mode, `_open_split` in `_batch`, `_settle_batch` behaviour, hooks `_start_how`/`_laneable` callers, eval prompts, the pre-audit hotspots and the performance lens.

Noticed: the dead-looking `DEPTH_MODEL` default (lanes.py:4411) and the `_split_refusal` wording could use a test.
