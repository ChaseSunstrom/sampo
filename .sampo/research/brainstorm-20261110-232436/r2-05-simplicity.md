# Brainstorm — lens: simplicity

Through the simplicity lens, the user's biggest pain is complexity: 573 messages, 70% repeats, "I shouldn't even need to say this." The existing idea list focuses on *adding* mechanisms (detectors, gates, lanes, local models). Simplicity says: the product should be *smaller*, not smarter in more places. The gap between "exists, used, effective" is mostly because there are too many moving parts to trust. Here are ideas that reduce, unify, and make the system legible.

- **Collapse the three "think" mechanisms into one pre-reply probe** (FEATURE) — value 5 — effort M — risk med — category: simplicity
  Why: The ideas above separately propose (a) a pre-action foresee checkpoint, (b) a user-ghost simulator, and (c) a steer-class generalizer. Three overlapping "think before you speak" steps is exactly the over-engineering the user is fighting. One local-model call, one prompt template, one output field (`preempt: [steer_id]`) serves all three. The evidence: "97% the agent already had what it needed" — one probe is enough.
  Done when: a single `sampo preflight` invocation (≤1 local-model turn) returns the same preemptions the three separate mechanisms would, measured on the 210 steer messages; no other "think" hook fires.

- **Delete every detector that only prints** (CLEAN) — value 5 — effort M — risk low — category: simplicity
  Why: "Detectors that only print a line, and preferences that only sit in memory, changed nothing." The pack lists T-0034 (audit run), T-0365 (generated README section), T-0828 (compact output rollout), T-0829 (lens scaling), T-0832 (shell prefilter) — several are print-only or deferred-with-no-measure. Each is a file the user must mentally model. Remove the ones with no live consumer in a session path (steer: "every capability must be called by a real session path").
  Done when: `sampo doctor --dead-arms` lists zero capabilities with no caller; the repo has fewer than 15 background jobs, each tied to a verb the user can run.

- **One verb, not five: `sampo next` is the whole loop** (FEATURE) — value 4 — effort L — risk med — category: simplicity
  Why: The user interacts via `sampo watch`, `sampo ship`, `sampo pause`, `sampo task`, `sampo ask`, `sampo drive`, `fm find`, `fm exam`, `fm genesis`, `fm decide`… The rename already shows the user is confused by two names. A single interactive prompt (`sampo next`) that shows the current state, offers the next 3 actions (work / ship / pause), and swallows the rest behind subcommands cuts the surface the user must remember. The steer "I shouldn't even need to send this message" means: fewer verbs to type.
  Done when: a new user can finish a task end-to-end by typing at most three `sampo next` selections; the README quick-start is under 10 lines.

- **Replace the Board's 9 panels with 3: what's running, what's next, what's wrong** (FEATURE) — value 4 — effort M — risk low — category: simplicity
  Why: The Board screenshot shows nine numbered panels. The user's own words: "the user is told…" — they read state, they don't explore it. Three panels (running lanes + merge train; queue + dependency graph; failures + steers caught) cover 90% of what they check. The other six (CPU by kind, card library, model per job, state folder, decision, test cells) are developer-facing and belong in a `sampo deep` subview, not the default.
  Done when: the default Board renders 3 panels; the other 6 are reachable via `sampo watch --web --all` but not visible without asking.

- **Steer memory is one file, not a hook chain** (CLEAN) — value 4 — effort S — risk low — category: simplicity
  Why: The pack shows steer handling spread across hooks, steer mining, `fm decide --check`, standing rules, and a nightly pass. The user's steers are just facts ("no ponytail on this project", "push to main without asking"). One `STEERS.md` at repo root, read at session start, is the whole mechanism. Every other steer mechanism is a duplicate of "read a file." The 56% missed-message bug (T-4161) exists because hooks are complex; a file is not.
  Done when: deleting all steer hooks and replacing them with a single `sampo steers` command (read + write `STEERS.md`) loses no steer coverage in the 573-message replay.

- **Local models: one task type, one model, one number** (FEATURE) — value 4 — effort M — risk med — category: simplicity
  Why: Ideas above propose `sampo try N --local`, local-model lanes, best-of-N, distillation, a "local model as default" — that's five local-model features. The user wants "use local models… measure their performance and keep improving." One feature: every S/M task optionally runs on a local model, and the Board shows one number — "local pass rate: 62%, gap: 38%." No best-of-N, no distillation pipeline, no try verb. Complexity is the enemy; one measured capability beats five unmeasured ones.
  Done when: `sampo local` shows one pass-rate number per task size; no other local-model verb exists in the help.

- **Cost per task is one line in the reply, not a dashboard** (CLEAN) — value 3 — effort S — risk low — category: simplicity
  Why: Ideas above propose "live cost per finished task number at the top of every reply" and a Board panel. Two surfaces for one number. The user reads replies; they don't watch a Board while Sampo works. One line: `✓ T-4116 done · 4.2s · $0.03 · local:claude=3:1`. No panel, no separate command.
  Done when: every completion message contains exactly one cost line; no Board panel shows cost.

- **Merge the 2836 research files into a 3-page digest** (CLEAN) — value 4 — effort M — risk med — category: simplicity
  Why: `.sampo/research/` has 2836 files. The user cannot navigate this. The standing rules mention "frontier digest refreshed every 3rd generation from the project's own research notes." One `RESEARCH.md` (3 pages: open questions, dead ends, next probes) is the surface the user and the agent actually use. The 2836 files become an archive the agent reads on demand, not a directory the user stares at.
  Done when: `.sampo/research/RESEARCH.md` exists, is under 200 lines, and is the only research file the agent cites in a reply.

- **One error message, not a stack of guards** (CLEAN) — value 3 — effort S — risk low — category: simplicity
  Why: The pack shows guard refusals, risk-budget parse-failures, Stop-hook nagging, and self-matching refusals (T-4162, T-4163, T-4164). The user sees a wall of red text and doesn't know which to fix. One guard, one message: `Refused: <command> matches <rule>. Rewrite: <suggestion>.` If the parse fails, say "parse failed" once, not "106 of 6." The risk budget is an internal number; the user should see one line.
  Done when: no session log shows more than one guard-refusal line per user action; the risk-budget number is not printed to the user.

- **The README is one screen, not a museum** (CLEAN) — value 3 — effort S — risk low — category: simplicity
  Why: The current README has logo, tagline, badges, board screenshot, "what it does" diagram, quick-start, how-it-works, Kalevala, Ward, features, docs, site. A new user scanning for "does this solve my problem" gets lost in the art. One screen: one paragraph (what it does), one command (`curl | bash`), one screenshot (the Board). Everything else is a link to `/docs`.
  Done when: the README is under 40 lines of prose; a new user can install and run `sampo watch` in under 2 minutes without scrolling past the first fold.

- **wild — "Sampo is just a git hook and a file"**: strip Sampo to a `git commit-msg` hook that runs one local-model check and a `SAMPO.md` file. Everything else is optional. (wild) (FEATURE) — value 4 — effort L — risk high — category: simplicity
  Why: The user's 573-message pain is that Sampo is a 9306-file project with 2836 research files and a dozen verbs. The radical simplicity: the *minimum* Sampo is one git hook (runs a local model on the diff before commit, says "OK" or "here's what's wrong") and one `SAMPO.md` (steers + state). Everything else (lanes, merge train, Board, genesis, ward) is an opt-in layer. The user installs 2 files, not 9306. The steer "must work in every project with no setup" is only true at this level.
  Done when: a fresh clone of any repo + `sampo install --minimal` adds exactly 2 files and 1 hook; `sampo watch` works with no other setup.

- **wild — "The user never types a verb again"**: Sampo reads the user's message and maps it to an action automatically; the CLI is a fallback, not the interface. (wild) (FEATURE) — value 5 — effort L — risk high — category: simplicity
  Why: The user types "turn ponytail off" and Sampo should just do it. The 210 steer messages are natural-language commands. A local model maps "do X" → `sampo <verb> <args>` silently. The user never learns the verb list. The 70% repeat rate drops because the agent *understands* "do the thing I said last time" without the user re-typing. The steer "I shouldn't even need to send this message" is literally: the agent should infer the verb from the message.
  Done when: in a 50-message replay, ≥80% of user messages that map to a known verb are auto-executed without the user typing the verb; the CLI is only used for the 20% that are ambiguous.

- **wild — "Sampo explains itself in one sentence when it errors"**: replace all error output with a single generated sentence: "I stopped because <reason>. To continue, <action>." No stack traces, no guard IDs, no risk numbers. (wild) (CLEAN) — value 4 — effort M — risk med — category: simplicity
  Why: The user's 10-times-same-bug complaint (T-4157) is partly because error output is too technical to act on. A local model reads the error state and writes one plain sentence. The user doesn't need to know it was a "guard parse-failure" — they need to know "I can't run that command, here's the fix." This is the "close-out legibility" idea (T-0795) taken to its limit: every output is one sentence.
  Done when: no Sampo output exceeds 2 sentences; a new user can interpret every error without reading docs.

- **wild — "Sampo forgets on purpose"**: a `sampo forget` command that clears the session's learned steers, caches, and state, resetting to a blank slate. The user's complaint is that Sampo *remembers* wrong things (settings drift, repeated refusals). A clean slate is simpler than debugging memory. (wild) (FEATURE) — value 3 — effort S — risk med — category: simplicity
  Why: "Settings drifting from what the user said" and "a refusal that names its own rewrite is hit again and again" are memory bugs. Rather than adding more memory-reconciliation mechanisms, give the user one command to wipe the slate. "I don't know what Sampo is remembering, just make it forget." This is simpler than any reconciliation algorithm.
  Done when: `sampo forget` clears all session state (steers, cache, refusal memory, promise ledger); the next message is treated as a fresh session; no state file survives.

Next question: What is the smallest set of files a new user must understand to trust Sampo's output, and which of the 9306 files does that set exclude?
Next question: If Sampo were a 200-line script instead of a 9306-file project, which three capabilities would it keep, and which ten would it drop?
