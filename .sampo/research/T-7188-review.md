**Verdict:** changes needed. The fix leaves the reported failure in place for any large non-archive tree, and two hunks belong to other tasks.

## lens: intent
- HIGH — plugin/lib/sampo/serve.py:663 (docstring 631-635) — the fix demotes only a fixed list of trees, so a big tree outside it still hides the source. Repro: 1200 tracked `docs/parser-notes/NNNN.md` listed before `src/parser.py`, title "Fix the parser". Both files score 1/1201 on "parser", ties keep git order, so src/parser.py lands at index 1200 and the PLAN_TOP cut (1000) drops it. The docstring's "docs tree" claim is false. Fix: rank by tree size or cap per top-level directory, and add a test with a non-archive tree. — high (traced, not run) — siblings: none found (grepped PLAN_SKIP_DIRS: serve.py:614, 661)
- MEDIUM — plugin/lib/sampo/serve.py:1505-1507 (_prompt) and :1746-1750 (cmd_run) — two hunks serve no T-7188 step. The T-7203 apostrophe change and the T-7259 gapped-to-pool routing are absent from main, and the T-7259 behaviour change has no test in this diff. Fix: drop both from this branch and land them under their own tasks. — high — siblings: none found (grepped T-7203|T-7259; lane serve.py only)

## lens: adversary
- MEDIUM — plugin/lib/sampo/serve.py:639 — `[\w./-]*\w\.\w+` backtracks quadratically on a long dot-free token in a brief body, and brief bodies are not capped (only "## Log" is skipped). The runner stalls synchronously in plan_heads. Repro, not run: `python3 -c "import re,time;t=time.time();re.findall(r'[\w./-]*\w\.\w+','a'*20000);print(time.time()-t)"`. Fix: add a `(?<![\w./-])` lookbehind, or cap the text before the regex. — medium (reasoned, not timed) — siblings: none found (grepped `[\w./-]*\w\.`)
- LOW — plugin/lib/sampo/serve.py:636-640 — the title words of every head in a batch are unioned, so head A's title promotes files in head B's prompt. This is the same class as past nit T-7054. Bounded, since `_written_plan` takes scope only from tracked files (serve.py:685). Fix: rank per head. — high — siblings: serve.py:670-674

## Acceptance criteria
- AC1 (src/widget.py listed for "Fix the widget parser"): met by reading (score 1/df, serve.py:663). Not run. It covers only word match and archive, so it misses the docs case above.
- AC2 (test_serve passes whole): not verifiable here (no shell).

## Implicit decisions
- Fixed skip list (archive, vendor, node_modules, third_party, dist, build) matched at any depth, so a source dir named build/ or dist/ ranks last (serve.py:614, 661).
- Named file = basename shared by at most 3 files. Title words are 3+ characters, with a stop list and naive plural stripping. Words are unioned across the batch. PLAN_TOP stays 1000.

## Not checked
- No tests run (no shell). Pre-audit hotspots: serve.py edges read (empty tracked, stop-word-only title, root files): no KeyError. test_serve edges not run.
- Step 2 is named in the brief but not defined, so hunk-to-step mapping is partial.
- Cost: `_ranked_tracked` tokenizes every tracked file per planning call. Not measured.
- Apostrophe change cleared: argv list with no shell (serve.py:866, Popen at 1775).
- Builder lens pass missing. Checklists read only through line 335 of 335, the Python section.

**Noticed:**
- Replace the fixed skip list with a per-directory cap (the real defect class).
- Split the stray T-7203 and T-7259 hunks off this branch.
- The context file has no Destructive sinks section, so none were listed.
