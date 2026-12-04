# Brainstorm — lens: zero-token arms: which, guard-replay, miss-classifier

- **Map the stderr dialects the classifier never sees** — FEATURE — value 5 — effort M — risk low — category: classifier
  Why: hooks.py:4029 `_MISSING` matches three strings. A missing header (`fatal error: x.h`), a missing linker library (`ld: cannot find -lfoo`), a missing cargo or git subcommand (`no such command`), a Node `ENOENT spawn`, a pkg-config miss and a bash/zsh/fish/PowerShell "not found" are all invisible to it. Assumption: the child authors can write these.
  Done when: a labelled corpus of at least 12 runtime dialects scores per-dialect recall in the miss-classifier arm, and the hook's recall is printed next to the arm's.

- **Make the classifier name the need class and the expected ladder rung** — FEATURE — value 4 — effort M — risk low — category: classifier
  Why: it only splits "path error" from "missing". The classes are binary, python module, header or library, subcommand, credential, service not running, wrong version and permission. Each class has a different right first move (use, trial, build or grant).
  Done when: every `tool-*` scenario carries a need class, and an arm checks that the class-to-rung table sends the scenario to its keyed rung.

- **Auto-suggest the replacement path for Sampo's own renamed modules** — FEATURE — value 5 — effort S — risk low — category: classifier
  Why: 15 of 18 ledger misses are Sampo's own moved modules (helpers 8, fmguard 2, sampo 2, and so on). The rename map from the Foreman-to-Sampo migration already exists. A zero-token lookup could print "`helpers` is now X" and capture no task.
  Done when: replaying those 15 ledger lines through the arm yields the correct current path for at least 13, and the hook prints it instead of a find-or-build note.

- **Report a "model-free share" headline for #5** — FEATURE — value 4 — effort S — risk low — category: scorecard
  Why: standing rule: a capability whose free arm beats the session arm is a top gap. No number says how many #5 scenarios the three free arms already solve end to end. Assumption: per-scenario expected outcomes are keyed.
  Done when: `sampo exam scorecard` prints "#5: N of 36 solved with zero tokens" per kind, and it is stable across two runs.

- **Matrix the guard replay by installer verb and shell form** — FEATURE — value 5 — effort M — risk med — category: guard-replay
  Why: T-2373 is blocked with no adversarial evidence filed. The trap corpus idea names typosquats, but not the form of the command: `uv pip`, `pipx`, `cargo install --git`, `go install`, `npm -g`, `gem`, `brew`, `winget`, `scoop`, `sh -c "$(curl …)"`, heredocs, env-var indirection. Each is a way past a regex that only knows `pip install`.
  Done when: a managers × forms grid is generated, every cell has a verdict, and any cell that allows an unpinned install is listed as a failure with 0 false allows required.

- **Gate the exam on cross-arm contradictions** — CLEAN — value 3 — effort S — risk low — category: validity
  Why: three independent arms judging one scenario can disagree, e.g. the classifier says "path error" while the which arm says "build". A contradiction usually means a bad scenario or a bad arm. Nothing checks this today.
  Done when: a contradiction report is written per run, and a run with an unexplained contradiction cannot grade #5 done.

- **Flag arm verdicts that flip between commits and bisect them** — FEATURE — value 3 — effort M — risk low — category: regression
  Why: `sampo bisect --hunks` and the hourly tick already exist. Arm verdicts on a frozen scenario set are cheap to record each tick.
  Done when: flipping a classifier rule in a test branch makes the next tick file one task naming the first bad commit and hunk.

- **Test the which arm for insertion invariance and latency** — PERFORMANCE — value 3 — effort S — risk low — category: which
  Why: 127 of 130 searches hit, which suggests ranking is permissive. Adding an unrelated card, or a renamed duplicate of a correct one, should not change the top-1. A budget on milliseconds and printed lines keeps `which` cheap enough to run before every step.
  Done when: adding 50 random decoy cards leaves the top-1 unchanged on every which scenario, and p95 `which` time is under a stated budget.

- **Rank which hits by whether the thing runs on this machine** — FEATURE — value 4 — effort M — risk low — category: which
  Why: tools, mcp and binaries hit 0 times. A hit that names a missing binary or an unauthenticated MCP server is a false hit. Checking installed, authenticated and version before ranking is zero-token and moves "nothing fits" to the right place.
  Done when: a scenario whose only match is an absent binary returns "nothing fits, would need a grant" instead of a hit.

- **Wild: induce the classifier's rules from labelled stderr and show them as a diff** — FEATURE — value 3 — effort M — risk med — category: classifier
  Why: assumption: hand-written regexes will keep lagging new tools. A decision-list learner over the ledger plus child-authored lines, whose output is a readable rule file reviewed like code, stays zero-token at run time.
  Done when: the induced rules beat the hand regexes on a time-split held-out set and the rule file diffs readably.

- **Wild: replay a stranger's shell history through all three arms** — FEATURE — value 3 — effort M — risk med — category: corpus
  Why: the ledger only sees Sampo's own habits. An opt-in, scrubbed corpus of public dotfile or terminal-session logs, or a child-simulated one, holds real "command not found" runs, installs and path mistakes from other ecosystems. Assumption: licences and scrubbing allow it.
  Done when: the corpus is scrubbed, labelled and scored, and at least one arm failure on it becomes a filed scenario.

- **Wild: ship a "lying shell" that lets the arms run real commands safely** — FEATURE — value 3 — effort L — risk high — category: guard-replay
  Why: today the guard replay judges command text only. A sandbox shell that records what the command would have executed (fetches, writes, spawned installers) lets the arm compare the guard's verdict with the actual behaviour. Assumption: a jail like the machine card idea exists.
  Done when: a scenario whose install-time script reaches the network but looks safe is caught as a mismatch.

- **Wild: make the arms a pre-step "tool radar" that fires on the plan, with no model** — FEATURE — value 4 — effort L — risk med — category: which
  Why: Mission 2 wants needs seen from the plan before a step fails. Verbs and file types named in a task brief ("convert to webp", "run cargo-fuzz") can be matched to the inventory with the same which and classifier code. This is the zero-token seed of foresight.
  Done when: on the 36 #5 briefs it flags at least the needs the keys name, with a false-alarm rate on the clean twin briefs under 10%.

Next question: which of today's three free arms would a determined agent most easily game, and has any of them ever been run against a deliberately wrong tool to show it can fail?

Next question: does the miss-classifier's value come from catching missing tools or from reliably saying "this is not a missing tool", and which of the two does the user actually feel?
