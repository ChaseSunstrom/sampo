---
id: T-8909
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:25:41Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Share a session as a private read-only page
## Raw request
> FEATURE: Share a session as a private read-only page
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Codex and Claude Code web share links. cli.py:11836 shares lessons only. Render a task's story, diff summary and evidence as a private page, with the private-term scan run before anything leaves the machine. Related: T-6268.
> DONE-WHEN: sampo session share writes a page for a task and refuses when the private-term scan finds a hit :: python3 plugin/tests/run.py test_cli -k session_share
## Interpretation
Reading 1 (chosen): `sampo session share TASK-ID [--out PATH]` renders one task's story (title, type/tier/status, request, interpretation, criteria, steps, evidence, log, git diff --shortstat of its commits) as one self-contained, escaped, read-only HTML file under the state folder (private: nothing is uploaded), redacted by c.redact, and REFUSES (exit nonzero, no file) when c.has_private finds one of the user's private terms in the raw text or the term list is unreadable. Reading 2 (ruled out): a hosted share link or an upload to a service, because the request says private page and the scan must run before anything leaves the machine; the file is the safe first step and a later upload can reuse the scan. Reading 3 (ruled out): sharing the agent session transcript (session.py events), because the DONE-WHEN says 'for a task' and transcripts hold raw tool output.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo session share T-ID writes an escaped HTML page holding the task title, criteria, steps and evidence, with paths redacted, and prints its path — verify with `python3 plugin/tests/run.py test_cli -k session_share_writes`
- [ ] sampo session share exits nonzero, names the hit count (not the term) and writes no file when a private term appears in the task text or the private-term list is unreadable — verify with `python3 plugin/tests/run.py test_cli -k session_share_refuses`
## Non-goals
## Approach (options → choice → why)
Option 1: add a `share` action to cmd_session in plugin/lib/sampo/session.py, with a render function share_page(p, b) and the scan, and a test class in plugin/tests/test_cli.py; likely outcome: small (about 80 lines), one verb users already look at for sessions, reuses need_brief, c.redact, c.has_private, c.write_atomic. Option 2: use-what-exists: extend `sampo task packet` (cli.py:1627, already redacted markdown handoff) with --html; likely outcome: packet redacts but never refuses on a private-term hit and has no diff summary or log, and the request names `session share`, so the verb would not exist. Option 3: do-less: just point users at task packet and skip the page; fails if: the criterion `sampo session share` must exist and refuse on a scan hit. Option 4: a new module share.py plus a hosted upload; fails if: no hosting target is decided, it needs credentials, and the scan-before-leaving guarantee is untestable offline. Choice 1 (80%): smallest change that meets the DONE-WHEN, and redact-only (packet style) would silently mask a hit where the request wants a refusal.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests first: class SessionShare(ForemanTestCase) in plugin/tests/test_cli.py with test_session_share_writes (new task with a criterion and evidence, run `sampo session share ID --out F`, assert the file exists, has the title and the criterion text, escapes '<script>' in the request, and has no home path) and test_session_share_refuses (write a term to c.state_dir()/c.PRIVATE_TERMS, put it in the task Raw request, assert nonzero exit, no file, and the term absent from stderr; plus a malformed term list also refuses); confirm both red  <- CURRENT
2. [ ] In plugin/lib/sampo/session.py add share_page(p, b, out): build sections from the brief (b.section for Raw request, Interpretation, Steps, Log; b.acceptance(); b.evidence()) plus `git diff --shortstat` over the task's commits when its sha is recorded, html.escape every field, wrap in a minimal themed page with a meta robots noindex and a 'read-only, private' banner; scan the raw text first with c.has_private (catch c.PrivateTermsUnreadable as a refusal) and raise cli.UsageError with the count only, then c.redact the page and c.write_atomic to --out or <state>/shares/<ID>.html
3. [ ] Wire it: add 'share' to the `session` action choices in plugin/lib/sampo/cli.py (~line 14336) with an --out argument and help text, and a cmd_session branch calling share_page; update the verb's help line and add one line to the docs that list session actions (grep docs for 'session start MESSAGE'); run both tests green, then `python3 plugin/tests/run.py test_session test_cli -k session` and `sampo check --affected` for regressions
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k session_share_writes` → ✗ exit 1 · run.py: no test matches test_cli with -k session_share_writes [ran] [world c30dcdb9a4] (2026-12-03T06:25:41Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k session_share_refuses` → ✗ exit 1 · run.py: no test matches test_cli with -k session_share_refuses [ran] [world c30dcdb9a4] (2026-12-03T06:25:41Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
