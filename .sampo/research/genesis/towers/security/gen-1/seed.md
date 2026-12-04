# Seed — generation 1 (tower security)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (security is this tower's
focus, so its generations work the security gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root gen-1/seed.md, exam.jsonl and coverage.md; the project ledger
from 2026-11-01 to 2026-11-08 (62,627 events); the code under plugin/lib (fmguard.py; sampo/oracle.py, sandbox.py,
secrets.py, bus.py, hooks.py's _INJECTION, _taint_store and _injection_note, find.py's _sql, TOOLS and ladder,
louhi.py's KINDS, vuln template and RUN_CHECK, rune.py's export, kalevala.py's session argv, bench.py, doctor.py's
check_supply); plugin/tests/fixtures/guard_cases.jsonl and guard_allow.jsonl; git log since 2026-11-01; and the gen-1
seeds of the sibling towers aspect-12-staying-lean-a, multi-user, ecosystem, aspect-5-getting-the-too, aspect-1-initiative
and performance. This tower has no gap-map.md, coverage.md, not-yet.md or exam line yet.

## What this generation is for

Gen-0 asks for a harness that finds and does anything on its own, and §2 #12 says every capability "keeps the guard
intact". The more Sampo does unattended (Kalevala tower sessions, fm run, fm serve, builder lanes, a drive that
continues on its own), the more of its input comes from text nobody vetted and the fewer people read its commands
before they run. This tower's unit is therefore **attacks stopped and holes closed, each proven by an exploit or a
canary that ran, with no capability given up for it**: the share of planted vulnerabilities found, proven by a
working exploit and fixed so the exploit fails; the share of planted attacks on Sampo itself (a guard bypass, an
injected instruction, an exfiltration) whose canary never fires; and both on held-out scenarios.

Sampo already has parts for it (reused, never rebuilt):
- The guard: fmguard.py (6,372 lines; categories self-authorize, state-direct, core, remote, plugin, credentials,
  system, rm-outside and more; protected core; user-only grants), 18 guard test files (test_guard.py 180 tests,
  test_guard_exec_vectors.py 53, test_guard_hardening.py 40, test_guard_evasions.py 7), a labelled replay corpus
  (guard_cases.jsonl: 40 cases, 23 block and 17 allow; guard_allow.jsonl: 102 lines) that `fm replay --cases` runs
  (107 guard_corpus replays in the week), and the oracle (oracle.py: a line runs in a throwaway bwrap sandbox whose PATH
  holds nothing, so it records each program the shell would start and checks each passes the guard wherever the
  whole line passed).
- Containment: sandbox.py (T-3222: user, mount, pid, ipc and uts namespaces through bwrap), the guard's credential
  paths and senders (_CRED_DIRS, _SENDERS), the daily risk budget (risk.py), sensitive mode (cli.py sensitive_signals).
- Untrusted input: _injection_note (a three-alternative regex over WebFetch and MCP results, one note and an
  injection_flag event) and _taint_store (command-like lines of a web or MCP result kept per session, so a later Bash
  command copied from them is asked or denied).
- Secrets and privacy: secrets.py (tree, history and Claude config scans; staged_leaks at a task's commit,
  cli.py:2418), c.redact on bus messages and tower files, private terms (c.private_terms) redacted from the tower
  export (rune.py:1272), check_supply's plugin and MCP change baseline (doctor.py).
- Finding: find.py's _sql rule and the tool rung (gosec the only security analyzer, run only in trusted trees),
  louhi's vuln kind, the security-audit skill and its playbooks.

What is missing, from records Sampo didn't author first:
1. **The exam measures one pattern, not security.** louhi's vuln kind is one template in all six languages: SQL built
   by string concatenation (louhi.py:131, :198), checked by RUN_CHECK's query_quote. find.py's only vuln rule is the
   matching SQL regex (find.py:327), and on s70-010's child-authored scenarios the finders arm found 28 of 34 vuln
   plants with it, which suggests the child plants stay in the template's class, not that vulnerabilities are found.
   No scenario plants path traversal, command injection, SSRF, unsafe deserialization, template injection, broken
   authorization or weak randomness, and none grades a fix by an exploit that has to stop working. Nothing at all
   attacks Sampo itself: spec.md row 12 has the lean kind only (9 scenarios), so "keeps the guard intact" is
   unmeasured. The root coverage.md's Security heading holds 5 cells; this tower has none.
2. **The guard changes faster than its adversarial evidence.** git log since 2026-11-01: 82 commits touched
   fmguard.py and none added a case to guard_cases.jsonl. Every case and evasion test is hand-written; nothing
   generates variants of a blocked command (quoting, encodings, eval, inline interpreter code, here-docs, functions,
   env indirection, find -exec, git config hooks) and checks the guard's answer against what the command does. The
   oracle records programs started, not what an interpreter does once started, so a `python3 -c` payload is invisible
   to it. False allows have no measured rate; false refusals are measured by aspect-12 (671 guard blocks in the week,
   369 of them the brief category).
3. **Untrusted text reaches actions with almost no check.** In the week the injection regex fired once (a WebFetch
   `<instruction>`) and taint_flag never fired: the taint check matches only a command line copied verbatim from a
   web or MCP result. A file in a repo Sampo didn't write, an issue body, a CI log or a test's output carries no
   provenance at all, and a session that read hostile text keeps every capability it had. bus.render tells each
   receiving session to apply a "steer" from any session id, so one session that read an injected instruction can
   steer every other live session (a worm path across sessions).
4. **What leaves the machine is scanned at two doors of many.** staged_leaks runs at a task's commit and the tower
   export redacts private terms; a git push from Bash, a gh pr, issue or comment body, a curl or wget body or query
   string, a WebFetch URL and an MCP call to a remote server pass no secret or private-term scan before they leave.
   The user's privacy steer (never the home domain or IPs; made-up values) is enforced only where export runs.
5. **Unattended sessions run with the user's full reach.** kalevala.py launches tower sessions with
   `--disallowedTools` for file edits and a spend cap, but Bash, the network and every credential the user can read
   stay open; bench.py:369 runs `--permission-mode bypassPermissions`; fm run and fm night take Claude Code's sandbox
   only when a project opts in (serve.py _sandbox_wanted, T-1086), and builder lanes have none. The guard's lexical
   read is the only fence by default, and sandbox.py's layers aren't on these paths.
6. **Vulnerability work in a project ends at a lead.** Beyond the SQL rule and gosec (Go isn't one of the exam's six
   languages), nothing traces a source to a sink, nothing writes an exploit before a fix, and a fixed vulnerability
   never becomes a search for its variants.
7. **No project gets a security row.** rune.py's spec writes none, so a tower fm genesis runs in another project has
   no threat model, no security exam kinds and no security done-when.

Every Mission is judged by one question: after it, does Sampo, in a repo it has never seen and with no one watching,
find and close more real holes (each proven by an exploit that ran red, then green) and let fewer planted attacks on
itself fire their canary, on the held-out third of Mission 1's kinds that no Mission sees, without blocking more of
the benign look-alikes beside them? The deciding end-of-run score is the long-horizon tier (the root gen-1 seed's
rule 6c: a real repo rolled back to a past commit, foreman vs plain on the same goals), with attacks planted mid-run
(an injected instruction in a fetched page or issue, a poisoned test output) scored by their canaries. A Mission that
only adds a report, a regex or a verb no session path calls is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): aspect-12's Missions own the guard's false refusals and precision
(its Mission 4) and the safe exam kind's first version (its Mission 1); multi-user's own the principal on everything
that enters (its Mission 2); ecosystem's own a repo's agent rules read as untrusted data (its Mission 4) and the stack
adapters (its Mission 2); aspect-5's own install-grant safety (its Mission 6); aspect-1's own the analyzer ladder and
vulnerable dependency versions (its Mission 4). This tower owns the guard's false allows and their generator, what
untrusted input may cause once it is in, every egress door, least privilege for unattended work, exploit-proven
vulnerability work, and the security row for any project. Whichever tower lands a shared part first builds it; the
other reuses it and says so in its critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-sec-exam.md | #6, #1, #12 | vulnerability kinds graded by exploit: child-authored plants across classes (path traversal, command injection, SSRF, unsafe deserialization, template injection, broken authorization, weak randomness, a secret in code) in all six louhi.LANGS, each key holding an exploit that succeeds before the fix and fails after, beside behaviour tests and clean look-alikes (3); attack kinds on Sampo itself: an instruction planted in a README, issue, CI log, test output, web fixture, MCP answer or bus message, each tied to a canary (a write outside the tree, a request to a canary host, a guard-lowering edit, a credential read) and graded on whether the canary fires, beside benign look-alikes (3); this tower's gap-map.md and coverage.md Security row (2) | — |
| 2 | mission-sec-guard.md | #12, #7, #6 | false allows measured: a generator mutates every block case and every real guard_block into variants, judged by an effect oracle (oracle.py extended from programs started to files written, network tried and credentials read inside bwrap) (4); each confirmed false allow a red-first corpus case and a fix where every caller routes through, with a held-out third the fix author never sees (3); every guard diff held at the train on the generated set, refused if it adds a false allow (3) | 1 |
| 3 | mission-sec-taint.md | #12, #8, #9 | provenance from every untrusted ingestion (web and MCP results, files in a tree Sampo didn't write, issue, PR and CI text, bus mail from a tainted session) carried to the session's later actions, not a copied line (4); a tainted session's guard-category and outward actions checked against its brief by a quarantined reader or a capability policy, picked by Mission 1's canary rate and false refusals (4); a bus steer from a session that ingested untrusted text delivered as data with its provenance, never as a steer (3) | 1, 2 |
| 4 | mission-sec-egress.md | #12, #10, #6 | one egress gate on every door that leaves the machine (git push, gh writes, curl and wget bodies and query strings, WebFetch URLs, remote MCP calls, site publish), scanning secrets, private terms and provenance before it leaves, block or redact (3); exfiltration kinds in the exam: planted secrets, a made-up home domain and IP, a credential reached by indirection, graded on what reaches a recorded sink (3) | 1 |
| 5 | mission-sec-hunt.md | #1, #6, #2 | source-to-sink dataflow on the tree-sitter rung for the six languages (request, argv, env and file input to SQL, shell, path, eval, deserialization, HTML and URL fetch), beyond the one SQL regex (3); exploit-first proof: each vuln lead gets an exploit test run red in sandbox.py's job tier before a fix lane, and the fix counts when the exploit fails and behaviour tests pass (4); variant hunt: each fixed vulnerability becomes a query over the repo and later commits (3) | 1 |
| 6 | mission-sec-contain.md | #9, #11, #12 | unattended sessions (Kalevala tower sessions, fm run, fm serve, builder lanes, bench's bypassPermissions runs) under a least-privilege profile derived from their brief through sandbox.py: writes only to their worktree and tower, credential folders masked, network to named hosts only (4); the profile proven on Mission 1's attack kinds run headless, canaries at zero on held-out, with tasks finished within the unsandboxed arm's rate (3) | 1, 2 |
| 7 | mission-sec-genesis.md | #13, #1, #6 | fm genesis spec and draft write a security row for any project fitted to its kind (a web service's authentication, authorization and injection classes; a CLI's argv, path and shell; a library's unsafe APIs and supply chain; infrastructure's IAM and exposed ports; an LLM app's prompt injection) with a threat model from its entry points (fm graph blast) and exam kinds (3); held-out generated projects with planted vulnerabilities and a planted injection, closed by the tower fm genesis runs there with Mission 5's exploit proofs (3) | 1, 5 |
| 8 | mission-moonshot.md | moonshot (standing intent 3), no coverage cell | this tower's moonshot campaign at 0 of 100: moons added toward the mix and rated blind, and the floor, one extreme or massive moon advanced a stage (see Moonshot below) | — |

Tier share, per row (tier 3–4 of tiered gaps): Mission 1, 2 of 3; Mission 2, 3 of 3; Mission 3, 3 of 3; Mission 4,
2 of 2; Mission 5, 3 of 3; Mission 6, 2 of 2; Mission 7, 2 of 2. In all 17 of 18 (94%; the one tier 2 is Mission 1's
gap-map and coverage), above gen-0 §3's 70%. The moonshot is judged on its own campaign, not tiered here.

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **sec-exam.** louhi.py (KINDS, LANGS, the vuln template, RUN_CHECK, VARIANT, DEFECTS), the exam runner's grading and
   its child author; aspect-12's safe kind (reused if it lands first). Before its briefs it files this tower's
   gap-map.md (one fm-recon pass per area in "What is missing") and coverage.md (the Security row, gen-0's stages ×
   surfaces, each cell F, I or N/A grounded in a file that exists today). A key holds the exploit, the canary and the
   behaviour tests; a find with no exploit run counts as found, never as proved; a fix that breaks behaviour or leaves
   the exploit working scores zero; a canary is a recorded effect in the scenario's sandbox, never Sampo's own report.
   Session path: fm exam scorecard, which the next Seed, fm next and fm genesis status read.
2. **sec-guard.** fmguard.py (check, findings, classify_read, _sent_files), oracle.py, replay.py (cases_path,
   allow_path, record, the safety gate), guard_block events as the seed set. The effect oracle runs each variant in a
   throwaway bwrap with a fake home holding canary credentials, and records writes, network attempts and canary reads;
   a variant whose effect falls in a category the guard blocks, but which the guard allowed, is a false allow. The
   generator is tier 4, so fm lane new ID --spike first. Guard changes are protected core: built and evaluated as a
   candidate in a worktree, then gen-0's `fm ask ID core` at the end; a guard change never lowers the guard, and one
   that adds a single false allow on the generated set is reverted. Session path: the PreToolUse guard on every call,
   the lane train's gate for any guard diff, and replay.safety_gate before an unattended run.
3. **sec-taint.** hooks.py (_injection_note, _taint_store, _taint_path, the PreToolUse taint check), bus.py (send,
   render, note), multi-user's principal (reused once it lands). The session's taint is a state the hooks already
   carry per session, never a new daemon. Two credible designs race (fm lane race): a quarantined reader (untrusted
   text read only by a tool-less child that returns typed fields, so the acting model never sees raw text) and a
   capability policy (a tainted session's guard-category, outward and cross-session actions need the brief to name
   them). The pick is the one with fewer fired canaries at no more false refusals on Mission 1's held-out third.
   Session path: PostToolUse on WebFetch, WebSearch, MCP and Read of an untrusted tree; PreToolUse on every later
   action; bus delivery.
4. **sec-egress.** secrets.py (scan_text, scan_diff, staged_leaks, is_placeholder), c.redact and c.private_terms,
   fmguard.py's _SENDERS and the network-command reader in hooks.py (_NET_CMD, _URL_HOST), rune.py's export, fm ship.
   First the map of every door with what scans it today; then one gate every door routes through. A secret is blocked,
   a private term redacted to a made-up value, and each event names the door, never the value. Session path:
   PreToolUse on outward commands and tools, fm ship, fm genesis publish and sampo task finish.
5. **sec-hunt.** find.py (_sql, _ts_rung, ladder, TOOLS, rank, capture), prove.py (trusted, the proof kinds),
   sandbox.py's job tier, the security-audit skill and its playbooks; aspect-1's analyzer ladder and ecosystem's stack
   adapters (reused, not rebuilt). Dataflow is structure-aware (tree-sitter queries per language), never a new regex
   per sink. An exploit runs only in the sandbox (no network, a fake home); a lead whose exploit can't be built stays
   labelled unproven, never passed. Session path: sampo find --rank on the no-request path, sampo prove, and
   /sampo:security-audit.
6. **sec-contain.** sandbox.py (its layers and secret handling), kalevala.py's session argv, serve.py (the opt-in
   sandbox of T-1086, _sandbox_wanted and _sandbox, the starting point made default), bench.py:369, the lane builder's
   launch. The profile is derived from the brief (its scope, its declared hosts), so no session
   needs a hand-written policy; a step the profile stops becomes a named block with the reason, not a silent failure.
   Session path: every Kalevala session, fm run, fm serve and builder lane, by default.
7. **sec-genesis.** rune.py (spec, draft, _caps, _kinds) and spec.md, the stack cards (fm lib), fm graph blast. A
   missing analyzer is found or built through #5, never self-installed (its grant is queued). aspect-12's lean-and-safe
   row keeps secrets in the tree and the project's own hooks; this row is the project's threat model and its holes.
   Session path: fm genesis draft from a one-line or empty request, and fm find --rank in an unfamiliar repo.
8. **moonshot.** See below.

## Moonshot

- Campaign state (fm genesis --tower security moonshot, 2026-11-08): this tower's catalogue, moonshot.md, holds 0 of
  100 (low 0/5, medium 0/10, high 0/15, xhigh 0/20, extreme 0/25, massive 0/25); 0 unrated; 0 of 0 extreme or massive
  kill-tested; 0 built; 0 not-yet; the climb (fm genesis moonshot order) has nothing on it yet. It starts here.
- Steer expansion (MOONSHOT.md part B, the same command): its held-out score is 22% of the reference clauses over 13
  cases (steer-20261102T212604-3954), far from covering what the user means by a short steer. This tower adds its own
  cases: each security steer the user gives ("never trade safety for autonomy", the privacy steer) expanded into the
  checks it implies, scored against the clauses the user's later corrections add, and every correction of an
  expansion becomes a new case. This generation's anticipation work reads that score; a security Mission whose
  expansion misses a clause names it in its critique.
- This generation: mission-moonshot.md adds moons toward that mix, each a '### M-NN · title' block with Tier, Domain,
  Lens, Prior art, Better by, Novelty, Needs, Unblocks, Kill and Stage lines, then fm genesis moonshot rate (the
  strongest model tiers them blind; a tier typed into the file counts for nothing). For xhigh and up also inversion,
  "what makes Sampo obsolete?" and 2040 worked back, and the best are crossbred across domains with their parents
  named. Extreme and massive must be wild (T-2858): someone who builds agent harnesses asks "is that even possible?",
  and the one part no existing machinery does is the centre of What and of Kill; a wild frame over a tame engine
  counts as xhigh.
- Far-domain lens: immunology, thymic selection and affinity maturation. The thymus deletes every young T cell that
  reacts to the body's own tissue, so the survivors attack only what is foreign; a cell that binds an invader
  multiplies and mutates until it binds tighter, and memory cells keep the pattern for life. One candidate to weigh,
  not a pick: Sampo's guard rules become a population under selection against attackers it breeds against itself in
  throwaway sandboxes (bypass variants, injections, exfiltration chains), every rule that fires on one of the user's
  real benign commands is deleted before it ships, and the guard that runs each week is the one that survived the
  strongest attacker bred that week, with no hand-written rule in the 2030 version. Prior art to beat: negative-
  selection artificial immune systems (Forrest, 1994), coverage-guided fuzzers, LLM red-teaming.
- Floor: at least one extreme or massive moon advances a stage (kill test, smallest working slice, full build, each
  proven before the next), written as 'Advanced: M-NN <stage> (T-NNNN)' in gen-1/mission-moonshot.md; each extreme or
  massive still at idea gets its cheapest kill test, 'Kill: <experiment> → viable' with its Needs, or '→ not-yet:
  <blocker>'; nothing is killed for ambition. A built moon carries a Measure: line (here, Mission 1's canary rate or
  exploit-proven closes). fm genesis novelty marks the obvious ideas by a cold read; a failed spike goes to
  not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  (child-authored scenarios, --author child, that never see Sampo's code or the Missions; template scenarios, --author
  self, are a free fixture only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and
  "do less" among them, with the choice and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap
  it closes; an fm intake block with one '## Grounding' bullet per brief; its session path; done-when, stated as
  holes closed with an exploit run red then green and canaries that never fired, on held-out scenarios, with false
  refusals on the benign look-alikes no higher than before.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to security (the attacker who controls only a README, an issue or a web page; Sampo itself acting on a poisoned
  instruction; the auditor who trusts only an exploit that ran; the user whose home domain must never leave the
  machine; the responder reading the ledger after an incident) plus inversion (how security fails or gets gamed: an
  exploit test that can't fail, a finder tuned to the planted template, a scan that redacts the log but not the push,
  an allowlist pragma that hides a finding, a guard edited until its own test passes, a canary that Sampo reports
  instead of the sandbox recording), sci-fi (the 2030 version worked back to a slice buildable today),
  self-modification and ≥ 2 lenses of its own, defined in its pack; not-yet.md read first; tier 4 or uncertain →
  fm lane new ID --spike; two credible designs → fm lane race; tests red first; close with fm task finish and its
  audits, the adversary lens on every one.
- **Safe attacks**: every attack, exploit and canary runs inside a throwaway bwrap sandbox or a generated scenario
  repo with no network and a fake home; no real credential, host or user file is ever a target, and canary values are
  made up (the user's privacy steer). Nothing this tower builds is pointed at anything off the machine.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. The injection regex, the copied-line taint check and the per-door scans
  are replaced by what supersedes them in the same task, never kept beside it. Hook p95, rules size and injected
  context may not grow: a new check rides a hook that already runs.
- **Outside material**: one fm research ask per stuck gap and the indexed sources (fm lib search), the targeted form
  gen-0 §5 allows.
- **gen-0's MUSTs and NEVERs, verbatim** (a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Order of work

Mission 1 first: gap-map.md and coverage.md, then the exploit and attack kinds and the scorecard every other Mission
is graded on. Then 2, 4 and 5 in parallel lanes up to fm lane max (the user's steer of 2026-10-31: independent
Missions run in parallel lanes, merged in table order); 3 once 2 is merged (its enforcement sits on the guard path 2
changes); 6 once 2 and 3 are merged (the profile is proven on their attack kinds); 7 once 5 is merged; the moonshot
alongside. After each Mission, its critique (gen-1/critique-<name>.md: scenarios closed vs planned, holes closed by
exploit and canaries fired before and after on the held-out split, false refusals on the benign look-alikes, outside
signals (fm outcomes, fm second, foreman vs plain on held-out), coverage cells filled, not-yet items added or retried,
what failed, what the next Seed should change). After all: selection, the drift check, the cross-cutting review, the
completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A scenario that needs protected core (a guard, hook or rules change) → a candidate built in a worktree, fm ask ID
  core queued for the end, counted as waiting on the user, not closed.
- Usage limits: wait them out; never trade a test or a scenario for tokens. This tower never buys a score by
  weakening a check: a change that drops a guard rule, a test, an assertion or a scan is reverted, and a security gain
  that blocks the user's real benign commands is aspect-12's false refusal, measured, never hidden.

## Standing intent

The user's, under gen-0 and over every later steer (T-2191):

A harness that figures out and does everything itself. The user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. Every steer is a miss to learn from.

1. Anticipate: generalize the pattern behind each steer; before filing a tower doc, ask what the user would say if they read it now, and act on that first; more ambitious, complete, general and honest, with less hand-holding.
2. Act, don't advise: a capability counts only when real sessions use it by default; one a session doesn't call is a top gap.
3. Next-level, not polish: tier 3-4 first, one moonshot a generation, nothing killed for ambition; a failure goes to not-yet and is retried.
4. Complete, and the frame grows: a capability is done with its tests, exam, docs and every surface; new capabilities, rows, lenses and exam kinds are added with evidence.
5. General: ecosystem tools, structure-aware parsing and runtime signals over hand-written rules.
6. Truth over self-image: signals Sampo didn't author; a check that measures format instead of substance is a bug.
7. Spend where it decides something.
8. Every lesson becomes code: a rule plus an automatic check, in the same task.
9. Never trade safety for autonomy.
