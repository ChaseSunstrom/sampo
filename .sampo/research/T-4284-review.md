**Verdict:** changes needed. The core logic holds, but I found two test scripts that probably break and one error path that hides a stop condition. I could not run any tests, because I have no Bash tool. Test claims below come from tracing the scripted replies.

## lens: correctness
- HIGH — plugin/tests/test_smith_cards.py:74-83 — The question test has an answer plan and no `--ask`, so `_wants_work` now spends one scripted reply on the judgment. That moves `f.said(2)` and `f.seen[1]["tools"]` by one. Trigger: run this test. Fix: add a `wants(False, ...)` reply as the edited tests in test_smith_small.py do, or run the full suite and fix whatever else fails. Confidence: medium-high, since it is traced and not run.
- MEDIUM — plugin/tests/test_code.py:492-503 — The AnyRequest question test has the same shift and probably passes by accident (the 400 after the end of the script falls back to `asks_change`). Fix: script the judgment reply explicitly. Confidence: medium.
- MEDIUM — plugin/lib/sampo/smith.py:~4236 — `except (CodeError, m.ModelError)` around the second plan slot also swallows `check_cap`, the served-context stop and the CLI tree-change stop, which `_ask` (619-648) raises as `CodeError`. A cap or a changed tree is then reported as "kept the first" and the run carries on. Fix: catch only the "no valid plan" case and `ModelError`, and let the stop conditions through. Confidence: high.
- MEDIUM — plugin/lib/sampo/smith.py:~4211-4215 — The answer arm of `_wants_work` is not gated on `run.guided` or non-CLI, but the RESEARCH arm is. Every answered non-ask run, including CLI and cloud planners, now pays an extra model call. The brief says the rule applies to local profiles only. Fix: gate both arms the same way. Confidence: medium-high.
- LOW — plugin/lib/sampo/smith.py:~4240 — When the second ask gives no valid plan, the run ends as an answer with exit 0. The note says "kept the first" and never says that a requested change went unmade. Fix: say so in the note and the closing event. Confidence: medium.
- LOW — plugin/lib/sampo/smith.py:~4195 — `wants_change` puts the model's `why` into a note event without sanitizing it, and `Run.emit` (926) does not strip terminal escapes either (`_answer` at 4366 does). Fix: filter it to printable characters. Confidence: medium.
- LOW — plugin/lib/sampo/smith.py:4174-4208 — `wants_change` calls `complete_retrying` directly, without `fit()` or the CLI tree check. Fix: route it through the same guarded path as `_ask`. Confidence: low-medium.

## Acceptance criteria
- Every guided local run sends a change request answered with an analysis back for a plan: met on the code path. `Run.guided = small or own_endpoint`, with `own_endpoint = guided_profile(profile)` (smith.py:4082). That covers a plain `sampo code --model <local>`.
- An exam run (`sampo exam run --agent smith`) is covered: met. The exam command line (louhi.py:4045-4054) passes no `--ask`, and loopback non-CLI profiles are guided.
- An answer that lists fixes it did not make is sent back: met for the RESEARCH arm and the answer arm.
- Tests not weakened: met. Resume.kill_mid_run and test_code_close_scaffold.py only gain the judgment reply (counts +1, `said(3)` to `said(4)`).
- Full suite green: not verifiable here.

## Checks that held
- The judgment is asked lazily, once per run. `--resume` with the cache gone asks once more and does not loop. The re-plan and the field-by-field ladder do not re-ask.
- The `--ask` read-only mode and any run with a `word` skip the judgment.
- The seed is fenced as data with `run.fence`. The judgment call uses thinking off and 120 tokens.
- A `ModelError` or timeout in `wants_change` falls back to the `asks_change` word lists, and the run does not fail.
- The second-slot failure restores `run.plan`, `form_gap` and `msgs`.

## Implicit decisions
- The fallback is the old word lists.
- The judgment is cached per run.
- It takes one second plan attempt, not a retry loop.
- The 120-token cap and the JSON shape `{"wants_change", "why"}`.

## Not checked
- No tests were run.
- I did not read the full test_code_worker.py CLI-planner tests at lines 77-99 and 677-682. They use the CLI planner with an answer reply and no `--ask`, so the answer arm will call the judgment there. They likely fall back harmlessly, but unconfirmed.

**Noticed:**
- `Run.emit` (smith.py:926) does not sanitize terminal escapes in any event text, so each note with model text is a potential injection point.
- docs/map/files-lib-1.md gets a hand-added line. If the map is generated, it will drift.
