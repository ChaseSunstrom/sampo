---
id: T-8157
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/recall.py, plugin/lib/sampo/traces.py, plugin/lib/sampo/fixes.py, plugin/lib/fmguard.py, plugin/lib/sampo/find.py, plugin/native/crates/sampo-fast/src/main.rs]
depends_on: []
source: discovered
created: 2026-11-29T18:39:10Z
updated: 2026-11-29T23:28:30Z
asked: derived
deferred_from: T-6689
batched_in: T-8451
---
# Review findings left on T-6689 after its fix rounds
## Raw request
> The lane pilot accepted T-6689 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/tests/test_guard_cases.py:407 T-6579 asked for two refusals to be fixed, the `cd LANE && python3 plugin/tests/run.py` false TMPDIR refusal and an intake heredoc of task prose refused as module-driving code, each with a regression test; the diff fixes only the cd-lane path (`_ru
> - intent: MEDIUM plugin/lib/sampo/hooks.py:4709 T-5500 named the top three categories (system 79, brief 71, core 60) to each get the rewrite or one-line start, but _FIXABLE_RULES holds only the two system rules, so brief and core blocks are still refused with no fix, and the split to a separate task i
> - intent: MEDIUM plugin/lib/fmguard.py:11288 T-5647 asked that `--help` or -h on a guarded verb is allowed, but the only exemption added is for `sampo serve`; `sampo agents uninstall --help` still reaches the existing `sampo agents uninstall` denial with no help exemption, so it is still refused.
> - intent: MEDIUM plugin/native/crates/sampo-fast/src/main.rs:115 The user's T-5626 done-when was `sampo outline ... main.rs` printing fn main as 57-75, but the acceptance list now says 115-133, and the decision log both keeps 57-75 as unmet and says the criterion now expects 115-133, so the user's lit
> - edge: MEDIUM plugin/lib/sampo/map.py:961 A TypeScript function whose return type is a multi-line object literal, `export function f(x: number): {` / `a: number;` / `b: string;` / `} {`, has its body's end set at the type's closing `}` (line 4 of the sample), so outline and sym report f as 1-4 instea
> - edge: MEDIUM plugin/lib/sampo/map.py:967 A Rust fn with a rustfmt-style where clause of two or more bounds, where the body's `{` is on line 4 or later of the definition, makes the `i >= start + 1` exit return None, so outline falls back to the indentation rule that T-5626 replaces and reports 1-9 fo
> - edge: MEDIUM plugin/lib/sampo/map.py:953 A JavaScript regex literal with one unbalanced paren, such as `/\(/g` in a function body, leaves nest at 1 for the rest of the definition, so the body's `}` is skipped and _brace_close returns None, and outline falls back to the indentation end (1-5 instead o
> - edge: LOW plugin/lib/sampo/map.py:941 _BRACE_LANGS lists .mjs but not .cjs, .mts or .cts, so a CommonJS or TypeScript-module file keeps the indentation end that T-5626 removes (a function ending at line 3 is reported as 1-5 when a doc comment follows).
> - edge: LOW plugin/hooks/compact:101 The new explicit_read check reads pl.get("tool_input") before the shadow and compact paths, so a non-dict tool_input (a string) raises AttributeError and the hook exits with a traceback, where the previous code passed the output through.
> - edge: LOW plugin/lib/sampo/recall.py:627 _PATH_IN_ERROR's second alternative, `(?:[\w.~-]+/)*[\w.-]+\.(?:py|…)`, backtracks quadratically over a long run of word characters with no '/' or '.', and fixes.on_failure passes the raw, untruncated error to failing_file, so a long unbroken token in a faili
> - operator: MEDIUM CHANGELOG.md:13 The release note says '--help on guarded verbs are no longer refused', but the only new --help exemption is for `sampo serve` (fmguard.py:11292-11293); `sampo agents uninstall --help` still hits the unconditional core finding at fmguard.py:11289-11290, so the note de
> - operator: LOW CHANGELOG.md:13 'the Bash output hook elides long explicit code reads' states the opposite of the change (the hook now passes short explicit reads through whole), and 'sampo outline ends Rust, JS and Go definitions' understates it: map.py:941-942 applies the brace rule to 16 extensions
> - operator: LOW CHANGELOG.md:13 The T-5642 change, which makes calling-card authoring runs show in the Board's hourly bar and recent rows (board.py:29 GROWS, board.py:197-198 admitted count, live.py:62 FLOW_OF), has no changelog line, so a user-visible Board change is undocumented.
> - operator: LOW plugin/lib/sampo/recall.py:617 failing_file runs the unbounded _PATH_IN_ERROR regex over the raw error text (hooks.py:8259 passes pl['error'] untruncated, and fixes.py:317 and recall.py note_failure call failing_file on it); a long run of [\w.-] characters with no '/' or known extensio
## Interpretation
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
- 2026-11-29T18:39:10Z created
- 2026-11-29T23:28:30Z batched into T-8451
## Follow-ups captured
